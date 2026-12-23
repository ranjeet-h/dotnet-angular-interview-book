# OpenAPI and Swagger

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

The backend team adds a new field to the order API. The Angular developer finds out only when the screen breaks. She asks on Teams, "What does `GET /api/orders/42` return now?" Nobody is sure, because the Word document about the API is six months old.

The QA team also wants to test the API without the UI. A partner company wants to call it too. Everyone needs a correct, always up-to-date description of the API. OpenAPI gives you that, and Swagger tools show it as a web page you can try.

## The idea in plain words

Think of a restaurant menu card. It lists every dish, what goes into it and the price. You do not walk into the kitchen to ask. A good restaurant prints the menu from the same system the kitchen uses, so the menu is never wrong.

- The menu card is the **OpenAPI document**, a JSON or YAML file.
- Each dish is an **endpoint**: the URL, the method, the inputs and the outputs.
- The waiter who takes your order from the menu is **Swagger UI**. You can try a call from the page.

**OpenAPI** is a standard format that describes a REST API: its URLs, parameters, request bodies, responses and security. **Swagger** is the old name of that format, and today it is the name of a set of tools around it, like Swagger UI.

## How it works

1. **ASP.NET Core collects endpoint data.** At startup, a part called **ApiExplorer** reads every controller action and minimal API endpoint. It notes the route, method, parameters and declared response types.
2. **A generator builds the document.** Swashbuckle, NSwag or the built-in `Microsoft.AspNetCore.OpenApi` package turns that data into an OpenAPI JSON document.
3. **The app serves the document.** It lives at a URL such as `/swagger/v1/swagger.json` (Swashbuckle) or `/openapi/v1.json` (built-in, .NET 9 and later).
4. **A UI reads the document.** Swagger UI, Scalar or ReDoc show it as a web page. You can send test calls from the page.
5. **Other tools read it too.** Code generators build an Angular client. Postman imports it. Azure API Management imports it to publish the API behind a gateway.

```mermaid
flowchart LR
    C[Controllers and minimal APIs] --> AE[ApiExplorer]
    X[XML comments and attributes] --> G
    AE --> G[Generator: Swashbuckle, NSwag or built-in]
    G --> D[openapi.json]
    D --> UI[Swagger UI or Scalar]
    D --> NG[Generated Angular client]
    D --> APIM[Azure API Management]
    D --> PM[Postman]
```

The document is only as good as what you tell ASP.NET Core. If an action returns `IActionResult` with no attributes, the document cannot know the response shape. So you add response types and XML comments.

## Code you would write at work

**Swashbuckle in ASP.NET Core 6 to 8.** This was in the `webapi` project template until .NET 8:

```csharp
// Program.cs (ASP.NET Core 6 to 8, package Swashbuckle.AspNetCore)
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();   // needed so minimal API endpoints appear too
builder.Services.AddSwaggerGen(c =>
{
    c.SwaggerDoc("v1", new OpenApiInfo { Title = "Orders API", Version = "v1" });

    // Read the /// comments. Needs <GenerateDocumentationFile>true</GenerateDocumentationFile> in the .csproj.
    var xmlFile = $"{Assembly.GetExecutingAssembly().GetName().Name}.xml";
    c.IncludeXmlComments(Path.Combine(AppContext.BaseDirectory, xmlFile));
});

var app = builder.Build();
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();     // serves /swagger/v1/swagger.json
    app.UseSwaggerUI();   // serves the page at /swagger
}
app.MapControllers();
```

**Built-in OpenAPI in ASP.NET Core 9 and later.** The template no longer includes Swashbuckle:

```csharp
// Program.cs (ASP.NET Core 9 and later, package Microsoft.AspNetCore.OpenApi)
builder.Services.AddControllers();
builder.Services.AddOpenApi();    // creates a document named "v1"

var app = builder.Build();
if (app.Environment.IsDevelopment())
{
    app.MapOpenApi();             // serves /openapi/v1.json
    // There is no UI in the box. Add one, for example Swagger UI from Swashbuckle.AspNetCore.SwaggerUI:
    app.UseSwaggerUI(o => o.SwaggerEndpoint("/openapi/v1.json", "v1"));
}
app.MapControllers();
```

Another common UI is **Scalar**, from the `Scalar.AspNetCore` package, added with `app.MapScalarApiReference()`.

**Describe responses so the document is complete.** Each status code gets its own line:

```csharp
/// <summary>Gets one order by its id.</summary>
/// <param name="id">The order id.</param>
/// <response code="200">The order.</response>
/// <response code="404">No order has this id.</response>
[HttpGet("{id:int}")]
[Produces("application/json")]
[ProducesResponseType(typeof(OrderDto), StatusCodes.Status200OK)]
[ProducesResponseType(typeof(ProblemDetails), StatusCodes.Status404NotFound)]
public async Task<ActionResult<OrderDto>> GetById(int id) { /* ... */ }
```

For minimal APIs, `TypedResults` describe the responses for you:

```csharp
// ASP.NET Core 7 and later. Results<Ok<T>, NotFound> tells OpenAPI both possible answers.
app.MapGet("/api/orders/{id:int}",
        async Task<Results<Ok<OrderDto>, NotFound>> (int id, IOrderService orders) =>
            await orders.GetAsync(id) is { } order ? TypedResults.Ok(order) : TypedResults.NotFound())
   .WithName("GetOrder")
   .WithTags("Orders")
   .WithSummary("Gets one order by its id");
```

**An "Authorize" button for JWT in Swagger UI** (Swashbuckle 6.x, which uses Microsoft.OpenApi 1.x):

```csharp
builder.Services.AddSwaggerGen(c =>
{
    c.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
    {
        Type = SecuritySchemeType.Http,   // the UI adds "Bearer " in front of the token
        Scheme = "bearer",
        BearerFormat = "JWT"
    });
    c.AddSecurityRequirement(new OpenApiSecurityRequirement
    {
        [new OpenApiSecurityScheme
        {
            Reference = new OpenApiReference { Type = ReferenceType.SecurityScheme, Id = "Bearer" }
        }] = Array.Empty<string>()
    });
});
```

Newer Swashbuckle versions and the built-in package use different classes for this. With the built-in package you add a **document transformer**, a class that edits the document before it is served. Check the docs for your package version.

**Generate an Angular client from the document** with OpenAPI Generator. Run it in the Angular project:

```bash
# Creates typed services and models under src/app/api
npx @openapitools/openapi-generator-cli generate \
  -i https://localhost:5001/openapi/v1.json \
  -g typescript-angular \
  -o src/app/api
```

**Swashbuckle on .NET Framework with Web API 2.** The `Swashbuckle` NuGet package (version 5) adds `App_Start/SwaggerConfig.cs`:

```csharp
// App_Start/SwaggerConfig.cs (ASP.NET Web API 2, Swashbuckle 5.x, Swagger 2.0 format)
GlobalConfiguration.Configuration
    .EnableSwagger(c =>
    {
        c.SingleApiVersion("v1", "Orders API");
        c.IncludeXmlComments(System.AppDomain.CurrentDomain.BaseDirectory + @"bin\Orders.Api.xml");
    })
    .EnableSwaggerUi();   // page at /swagger
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: WCF, ASMX | WSDL describes SOAP services. No OpenAPI. | "For SOAP we shared the WSDL. For REST we use OpenAPI." |
| .NET Framework 4.x: Web API 2 | `Swashbuckle` 5.x package. Swagger 2.0 format. Setup in `SwaggerConfig.cs`. UI at `/swagger`. NSwag also works here. | "In our Web API 2 project we used Swashbuckle 5 with XML comments." |
| ASP.NET Core 2.x to 8 | `Swashbuckle.AspNetCore` or NSwag, both OpenAPI 3.0. From .NET 5, the `webapi` template turned on Swashbuckle by default. | "AddSwaggerGen, UseSwagger and UseSwaggerUI. ApiExplorer feeds the generator." |
| ASP.NET Core 9 | Built-in document generation: `AddOpenApi()` and `MapOpenApi()` from `Microsoft.AspNetCore.OpenApi`. The template drops Swashbuckle and ships no UI. The document can also be made at build time with the `Microsoft.Extensions.ApiDescription.Server` package. | "From .NET 9 Microsoft generates the document itself. We add Swagger UI or Scalar for the page." |
| ASP.NET Core 10 and later | The built-in package moves to OpenAPI 3.1, can also serve YAML and can read your XML comments. Check the docs for your version. | "Same idea. The document format moved to OpenAPI 3.1." |

## Interview questions

### Q1. What is OpenAPI, and how is it different from Swagger?

**Say this first:** OpenAPI is a standard format, in JSON or YAML, that describes a REST API. Swagger was the old name of that format up to version 2.0. Today "Swagger" means the tools around it, like Swagger UI and Swagger Editor.

<details>
<summary>Deeper answer</summary>

The format started as the Swagger Specification. In 2015 it was given to the OpenAPI Initiative, under the Linux Foundation. Version 3.0 was released under the new name, OpenAPI 3.0. So "Swagger 2.0" and "OpenAPI 3.x" are versions of the same idea.

A document has these main parts:

- `info`: the title and version of the API.
- `paths`: each URL with its methods, parameters and responses.
- `components`: shared schemas, like `OrderDto`, and security schemes.
- `servers`: the base URLs.

</details>

**Follow-ups:**
- What does the OpenAPI document of your current project look like?
- Which tools in your team read the document?

**Avoid saying:** "Swagger is the UI and OpenAPI is the API." OpenAPI is the description format, not the API.

### Q2. How do you add Swagger to an ASP.NET Core API? What changed in .NET 9?

**Say this first:** Up to .NET 8, I add the Swashbuckle.AspNetCore package and call `AddSwaggerGen`, `UseSwagger` and `UseSwaggerUI`. From .NET 9, Microsoft builds the document with `AddOpenApi` and `MapOpenApi`. The template no longer ships Swashbuckle, so I add a UI like Swagger UI or Scalar myself.

<details>
<summary>Deeper answer</summary>

Microsoft moved away from Swashbuckle because the project was not keeping up with new .NET releases for a while. The built-in package works with Native AOT and fits minimal APIs. Swashbuckle is still maintained and many teams keep it, so both are fine to use.

With the built-in package you customise the document with transformers:

- **Document transformers** change the whole document, for example to add a security scheme.
- **Operation transformers** change one endpoint.
- **Schema transformers** change one model's schema.

</details>

**Follow-ups:**
- Would you move an existing Swashbuckle project to the built-in package? (Only if there is a reason, like AOT.)
- What is NSwag, and how is it different? (It also generates C# and TypeScript clients.)

**Avoid saying:** "Swagger is removed from .NET 9, so we cannot use it." Only the template changed. The package still works.

### Q3. How does Swashbuckle know which endpoints and models exist?

**Say this first:** It reads ApiExplorer. ApiExplorer is a part of ASP.NET Core that lists every action and endpoint with its route, method, parameters and response types. Swashbuckle turns that list into OpenAPI, and reads XML comments for descriptions.

<details>
<summary>Deeper answer</summary>

For controllers, `AddControllers()` registers ApiExplorer. For minimal APIs you need `AddEndpointsApiExplorer()`.

The models come from reflection on the parameter and return types. That is why `ActionResult<OrderDto>` gives a better document than `IActionResult`. With `IActionResult`, you must add `[ProducesResponseType]` for each status code.

To hide an endpoint, use `[ApiExplorerSettings(IgnoreApi = true)]` on a controller or action. For minimal APIs use `.ExcludeFromDescription()`.

</details>

**Follow-ups:**
- Why does my endpoint not show in Swagger? (No HTTP method attribute, or hidden by ApiExplorer settings.)
- How do you show enums as names instead of numbers?

**Avoid saying:** "It calls the endpoints to see what they return." It only reads metadata. It never calls your code.

### Q4. How do you document the response types and status codes of an action?

**Say this first:** I return `ActionResult<T>` so the success type is known. Then I add one `[ProducesResponseType]` per status code, like 200, 400 and 404. I also add XML comments with `<summary>` and `<response>` tags for the descriptions.

<details>
<summary>Deeper answer</summary>

Steps:

1. Turn on `<GenerateDocumentationFile>true</GenerateDocumentationFile>` in the `.csproj`.
2. Add `<NoWarn>$(NoWarn);1591</NoWarn>` so public members without comments do not flood you with warnings.
3. Call `IncludeXmlComments` in Swashbuckle.

You can avoid repeating attributes with **API conventions**. `[ApiConventionType(typeof(DefaultApiConventions))]` applies common response codes based on action names like `Get`, `Post` and `Put`. For minimal APIs, `TypedResults` with `Results<Ok<T>, NotFound>` describe the responses from the return type.

</details>

**Follow-ups:**
- What type is the body of a 400? (`ValidationProblemDetails`)
- How do you add an example request body to the document?

**Avoid saying:** "Swagger finds all status codes automatically." It cannot see `return NotFound()` inside your code.

### Q5. How do you test a JWT-protected API from Swagger UI?

**Say this first:** I add a security definition for a bearer token and a security requirement that uses it. Swagger UI then shows an "Authorize" button. I paste a token there, and the UI sends it in the `Authorization` header on every call.

<details>
<summary>Deeper answer</summary>

With Swashbuckle you call `AddSecurityDefinition` and `AddSecurityRequirement`. With the built-in package you add a document transformer that puts the scheme into `components.securitySchemes`.

For Azure AD (Microsoft Entra ID), you can also set up the OAuth2 flow in Swagger UI. Then the UI opens the Microsoft login page and gets the token for you. That needs an app registration with a redirect URL for the Swagger page.

</details>

**Follow-ups:**
- Where do you get a token for local testing?
- Should the "Authorize" setup be on in production?

**Avoid saying:** "Swagger UI bypasses authentication." It sends a normal request. The API still checks the token.

### Q6. Should Swagger be turned on in production?

**Say this first:** Usually not for public APIs. The document shows every endpoint and model, which helps an attacker map the system. I turn the UI on only in Development and test environments, or protect it behind login or the internal network.

<details>
<summary>Deeper answer</summary>

Options teams use:

- Wrap `UseSwagger` and `UseSwaggerUI` (or `MapOpenApi`) in `if (app.Environment.IsDevelopment())`.
- Keep the document but require auth on its route. With the built-in package, `app.MapOpenApi().RequireAuthorization()` works because it is a normal endpoint.
- Publish the API through Azure API Management. APIM gives partners a developer portal built from the same document. The app itself does not expose Swagger.

For a partner API, a public document is a feature, not a risk. The decision depends on who the users are.

</details>

**Follow-ups:**
- How does Azure API Management use the document?
- Does hiding Swagger make the API secure? (No. Every endpoint still needs real auth.)

**Avoid saying:** "Hiding Swagger is our security." Security comes from auth on each endpoint.

### Q7. What is the difference between code-first and design-first (contract-first) APIs?

**Say this first:** In code-first, we write the controllers and generate the OpenAPI document from the code. In design-first, we write the OpenAPI document first, agree on it with the frontend and partners, then build the code to match it. Code-first is faster for one team. Design-first is better when many teams depend on the contract.

<details>
<summary>Deeper answer</summary>

Design-first steps:

1. Write the YAML in Swagger Editor, Stoplight or Visual Studio Code.
2. Review it with the Angular team, QA and partners.
3. Generate server stubs and client code, or write them by hand.
4. In CI, check that the running API still matches the contract.

Design-first lets the frontend start early with a mock server built from the contract. Code-first risks the document changing by accident when someone renames a property.

</details>

**Follow-ups:**
- How would you catch a breaking change in the API contract in an Azure DevOps pipeline? (Generate the document at build time and compare it with the last version.)
- Have you used a mock server built from OpenAPI?

**Avoid saying:** "Design-first means no code." The code still has to be written and kept in sync.

### Q8. How do you keep the Angular models in sync with the API?

**Say this first:** I generate them from the OpenAPI document. Tools like NSwag or OpenAPI Generator create typed Angular services and TypeScript interfaces. When the API changes, we regenerate, and the TypeScript compiler shows every place that breaks.

<details>
<summary>Deeper answer</summary>

Two common setups:

1. **Generate in the build.** The .NET build writes `openapi.json` with `Microsoft.Extensions.ApiDescription.Server` (.NET 9 and later) or the Swashbuckle CLI. A pipeline step then runs the generator and commits or publishes the Angular client.
2. **Generate by hand.** A developer runs an npm script after API changes and commits the generated folder.

Do not edit generated files. Wrap them in your own service if you need extra logic like caching. Generated clients also stop typos in URLs.

</details>

**Follow-ups:**
- What breaks if a property becomes nullable in C#? (The TypeScript type becomes `string | null`, so templates must handle it.)
- Would you commit the generated code or build it in CI?

**Avoid saying:** "We copy the C# classes into TypeScript by hand." It works for a week, then they drift apart.

### Q9. How do you show several API versions in Swagger?

**Say this first:** I create one OpenAPI document per version, like `v1` and `v2`. With the Asp.Versioning packages, ApiExplorer groups endpoints by version. Swagger UI then shows a dropdown to switch between the versions.

<details>
<summary>Deeper answer</summary>

With Swashbuckle, call `SwaggerDoc` once per version, and add one `SwaggerEndpoint` per version in `UseSwaggerUI`. The `Asp.Versioning.Mvc.ApiExplorer` package sets the group name of each endpoint to its version.

With the built-in package (.NET 9 and later), call `AddOpenApi("v1")` and `AddOpenApi("v2")`. Each document is served at `/openapi/v1.json` and `/openapi/v2.json`.

For more on versioning itself, see [API versioning, pagination and filtering](api-versioning-pagination-and-filtering.md).

</details>

**Follow-ups:**
- How do you mark a version as deprecated in the document?
- Which versioning style do you prefer: URL, header or query string?

**Avoid saying:** "One document holds all versions." Then clients cannot tell which endpoint belongs to which version.

### Q10. How did you add Swagger to a .NET Framework Web API 2 project?

**Say this first:** I installed the `Swashbuckle` NuGet package, version 5. It adds `SwaggerConfig.cs` in `App_Start`. There I call `EnableSwagger` with `SingleApiVersion` and `IncludeXmlComments`, then `EnableSwaggerUi`. The page opens at `/swagger`, and the format is Swagger 2.0.

<details>
<summary>Deeper answer</summary>

Things to know about that setup:

- It produces Swagger 2.0, not OpenAPI 3. Some newer tools expect 3.0, but most still read 2.0.
- The XML file path must point into the `bin` folder, and the project must have "XML documentation file" turned on in its build settings.
- Actions that share a route and method confuse it. The fix is clear attribute routes.
- NSwag also supports Web API 2 and can generate TypeScript clients from it.

When you move to ASP.NET Core, switch to `Swashbuckle.AspNetCore` or the built-in package. The old package does not work on Core.

</details>

**Follow-ups:**
- How did your Angular app call the old API? Did you generate a client?
- What changed in the document when you moved to .NET Core?

**Avoid saying:** "Swagger needs .NET Core." Swashbuckle 5 ran on Web API 2 for years.

## Mistakes in real projects

1. **Swagger page fails with "Ambiguous HTTP method".** A public controller method has no `[HttpGet]` or `[HttpPost]`. Fix: add the attribute, or mark helper methods `[NonAction]` or `private`.
2. **"Conflicting schemaIds" error.** Two classes with the same name, like `Orders.Dto.Item` and `Billing.Dto.Item`. Fix: rename one, or call `c.CustomSchemaIds(t => t.FullName)`.
3. **App crashes at startup after publish.** The XML comments file is not in the publish folder, so `IncludeXmlComments` throws. Fix: turn on `GenerateDocumentationFile` in the `.csproj`, not only in Visual Studio settings for Debug.
4. **The document shows only `200 OK` with no body.** Actions return `IActionResult` with no attributes. Fix: use `ActionResult<T>` and `[ProducesResponseType]`.
5. **Enums show as numbers.** The Angular team sees `status: 2`. Fix: add `JsonStringEnumConverter` to the JSON options, so both the JSON and the document use names.

## Compare with

| | Swashbuckle.AspNetCore | NSwag | Microsoft.AspNetCore.OpenApi |
| --- | --- | --- | --- |
| Makes the document | Yes | Yes | Yes (.NET 9 and later) |
| Includes a UI | Swagger UI | Swagger UI and ReDoc | No, add one |
| Generates clients | No (use another tool) | Yes, C# and TypeScript | No |
| Works on .NET Framework | No (use the older `Swashbuckle` 5) | Yes | No |
| Native AOT friendly | No | No | Yes |

## Where I used this

- Which tool made your API document: Swashbuckle, NSwag or the built-in package?
- Did your Angular team generate a client from it, or write models by hand? What went wrong?
- Was Swagger UI open in production? Who decided, and why?
- Did you import the document into Azure API Management or Postman for QA?

## Remember this

- OpenAPI is the format. Swagger is the old name, and now the tools, like Swagger UI.
- ApiExplorer feeds the generator. Use `ActionResult<T>`, `[ProducesResponseType]` and XML comments for a full document.
- Up to .NET 8: Swashbuckle (`AddSwaggerGen`). From .NET 9: built-in `AddOpenApi` and `MapOpenApi`, add your own UI.
- Web API 2 used the `Swashbuckle` 5 package and the Swagger 2.0 format.
- Generate the Angular client from the document. Keep the UI off, or protected, in production.
