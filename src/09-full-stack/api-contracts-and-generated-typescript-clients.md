# API contracts and generated TypeScript clients

> Type: A · Level: Mid · Asked in: full stack, frontend, backend · Checked on: 2026-12-22

## Why this exists

A backend developer renames `CustomerName` to `Name` in a C# DTO. The API builds, and all its tests pass. In Angular, the interface still says `customerName`. TypeScript cannot see the change, so it does not complain. In production, the customer list shows empty names.

This happens because the Angular team copied the C# classes by hand into TypeScript. The two sides drifted apart. Nobody noticed until a user did.

An API contract fixes this. One file describes the API, and the TypeScript code is generated from it. When the API changes, the Angular build fails at the exact lines that need a fix.

For how to create the OpenAPI document in .NET, see [OpenAPI and Swagger](../05-aspnet-core/openapi-and-swagger.md). This page is about using it across the stack.

## The idea in plain words

Think of a railway reservation chart. The railway prints one chart with the train number, coaches and berths. The TTE, the station display and the passenger app all read from that one chart. Nobody keeps a private copy in a notebook.

- The chart is the **API contract**, an OpenAPI document.
- The TTE and the passenger app are the API and the Angular app.
- Printing the display boards from the chart is **code generation**.

An **API contract** is a written agreement about what an API accepts and returns: URLs, methods, fields, types and status codes. **OpenAPI** is the standard format for that agreement, in JSON or YAML. A **generated client** is TypeScript code, made by a tool from the OpenAPI document. It has typed services and interfaces you call from Angular.

## How it works

1. **Write the API in C#.** Controllers or minimal API endpoints return DTOs. A **DTO** (data transfer object) is a class whose only job is to carry data over the wire.
2. **Produce the OpenAPI document.** Swashbuckle, NSwag or the built-in `Microsoft.AspNetCore.OpenApi` package reads the endpoints and DTOs. It writes `openapi.json`.
3. **Save the document in the repo.** Then every pull request shows the contract change as a diff. A reviewer sees "this field was removed" in plain JSON.
4. **Generate the TypeScript client.** A tool like NSwag or OpenAPI Generator reads `openapi.json`. It writes Angular services that use `HttpClient`, plus interfaces for every DTO.
5. **Use the generated services in Angular.** Components and stores call `customersService.getCustomer(id)`. They never write URLs by hand.
6. **Check it in the pipeline.** In Azure DevOps, a build step creates the document and the client again. If the output is different from what is in the repo, the build fails. So nobody can forget to regenerate.

```mermaid
flowchart LR
    CS[C# controllers and DTOs] --> GEN1[Swashbuckle, NSwag or built-in]
    GEN1 --> DOC[openapi.json in the repo]
    DOC --> GEN2[NSwag or OpenAPI Generator]
    GEN2 --> TS[Angular services and interfaces]
    TS --> APP[Components call typed methods]
    DOC --> PR[Pull request shows contract diff]
```

There are two ways to start:

- **Code-first:** you write the C# code, and the document comes from it. Most .NET teams do this.
- **Design-first** (also called contract-first): you write the OpenAPI file first, and agree on it with the frontend team. Then both sides build against it at the same time.

## Code you would write at work

**1. Make the C# contract honest.** Nullable reference types and attributes decide what the document says:

```csharp
// .csproj: <Nullable>enable</Nullable>, so "string?" becomes nullable in OpenAPI
public record CustomerDto(
    int Id,
    string Name,               // required and not null in the contract
    string? Phone,             // nullable in the contract, "string | null" or optional in TypeScript
    CustomerStatus Status,     // an enum: decide if it goes as a number or a string
    DateTime CreatedOn);       // JSON has no date type. It travels as an ISO 8601 string.

[HttpGet("{id:int}")]
[ProducesResponseType(typeof(CustomerDto), StatusCodes.Status200OK)]   // each status code goes into the contract
[ProducesResponseType(typeof(ProblemDetails), StatusCodes.Status404NotFound)]
public async Task<ActionResult<CustomerDto>> Get(int id) { /* ... */ }
```

**2. Send enums as strings.** Then the contract and the logs show `"Active"`, not `1`:

```csharp
builder.Services.AddControllers()
    .AddJsonOptions(o => o.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter()));
```

**3. Generate the Angular client with OpenAPI Generator.** Run it from the Angular project:

```bash
# Needs Java on the machine. Writes services and models under src/app/api.
npx @openapitools/openapi-generator-cli generate \
  -i ../Orders.Api/openapi.json \
  -g typescript-angular \
  -o src/app/api
```

**4. Point the generated client at the right server.** The `typescript-angular` generator exports a `BASE_PATH` token:

```typescript
// app.config.ts (Angular 15+ standalone)
import { BASE_PATH } from './api';

export const appConfig: ApplicationConfig = {
  providers: [
    provideHttpClient(withInterceptors([errorInterceptor, authInterceptor])), // interceptors still run
    { provide: BASE_PATH, useValue: environment.apiUrl },
  ],
};
```

**5. Use it in a component.** The method name comes from the `operationId` in the document:

```typescript
// Angular 17.1+ (signal inputs)
export class CustomerDetailComponent {
  private readonly customers = inject(CustomersService); // generated, never edited by hand
  readonly id = input.required<number>();

  // If the API renames a field, this line stops compiling. That is the point.
  customer$ = toObservable(this.id).pipe(switchMap(id => this.customers.getCustomer(id)));
}
```

**6. Fail the Azure DevOps build when the client is out of date.**

```yaml
# azure-pipelines.yml, after the API build step has written openapi.json
- script: |
    npx @openapitools/openapi-generator-cli generate -i ../Orders.Api/openapi.json -g typescript-angular -o src/app/api
    git diff --exit-code -- src/app/api ../Orders.Api/openapi.json
  workingDirectory: web
  displayName: 'Check the API contract and the generated client are up to date'
```

`git diff --exit-code` returns a non-zero code when files changed. So the step fails and the pull request cannot merge.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: Web API 2 | `Swashbuckle` 5.x creates a Swagger 2.0 document. NSwag also works and can generate TypeScript and C# clients. WCF used WSDL as its contract instead. | "On Web API 2 we used Swashbuckle 5 for Swagger 2.0, and NSwag to make the TypeScript client." |
| ASP.NET Core 2.x to 8 | `Swashbuckle.AspNetCore` or NSwag, both OpenAPI 3.0. `[ProducesResponseType]` and XML comments fill in the details. | "Swashbuckle made the document. We generated the Angular client from it." |
| ASP.NET Core 9 | Built-in `Microsoft.AspNetCore.OpenApi` with `AddOpenApi()` and `MapOpenApi()`. The `webapi` template no longer includes Swashbuckle. The document can also be created at build time. | "We moved to the built-in package and generate the document during the build." |
| ASP.NET Core 10 and later | The built-in package moves to OpenAPI 3.1. Check that your TypeScript generator supports 3.1. | "Before upgrading, we checked our generator could read OpenAPI 3.1." |
| AngularJS 1.x | Hand-written `$http` services, or NSwag's AngularJS template. | "In AngularJS we wrote services by hand, so field names drifted." |
| Angular 2 to 22 and later | Generators make `@Injectable` services that use `HttpClient`. Interceptors still apply. Newer generator versions may offer standalone-friendly provider functions. Check your generator's docs. | "The generated services are normal Angular services. Our interceptors still add the token." |

## Interview questions

### Q1. How do you keep Angular models in sync with the .NET API?

**Say this first:** I do not write them by hand. The API produces an OpenAPI document, and we generate the TypeScript services and interfaces from it with NSwag or OpenAPI Generator. When the API changes, we regenerate, and the TypeScript compiler shows every place that breaks.

<details>
<summary>Deeper answer</summary>

Hand-written interfaces are a promise nobody checks. TypeScript types do not exist at run time. So a wrong interface compiles fine and fails only with real data.

With generation, the chain is checked at each step:

- C# compiler checks the DTO.
- The document is a file in the repo, so the pull request shows what changed.
- The TypeScript compiler checks every use of the generated types.
- The pipeline fails if someone forgot to regenerate.

</details>

**Follow-ups:**
- Do you commit the generated code, or generate it on every build?
- What do you do when the generated code is not good enough? (Wrap it in your own service. Never edit generated files.)

**Avoid saying:** "We copy the C# classes into TypeScript." It works until the first rename.

### Q2. What is a breaking change in an API contract?

**Say this first:** A breaking change is any change that makes an existing client fail. Examples: removing or renaming a field, changing its type, making an optional input required, or removing an enum value. Adding a new optional field or a new endpoint is usually safe.

<details>
<summary>Deeper answer</summary>

| Change | Breaking? |
| --- | --- |
| Add an optional property to a response | No, old clients ignore it |
| Add a required property to a request | Yes, old clients do not send it |
| Rename or remove a response property | Yes |
| Change `int` to `string` | Yes |
| Add a new enum value to a response | Maybe. Old clients may not handle it in a `switch` |
| Change a status code, like 200 to 201 | Maybe, if a client checks the code |

For a real break, you add a new API version, like `/api/v2/...`. Keep the old one until all clients move. A contract diff tool in the pipeline can spot breaking changes in `openapi.json` before merge.

</details>

**Follow-ups:**
- How do you version a .NET API? (URL segment, query string or header, with the `Asp.Versioning` packages)
- How long would you keep an old version alive?

**Avoid saying:** "Adding a field is always breaking." Adding an optional response field is the normal safe way to grow an API.

### Q3. What is the difference between code-first and design-first APIs?

**Say this first:** In code-first, we write C# controllers, and the OpenAPI document is created from the code. In design-first, we write the OpenAPI file first and agree on it, then build the code to match. Code-first is faster for one team. Design-first is better when several teams build in parallel.

<details>
<summary>Deeper answer</summary>

With design-first, the Angular team can start on day one. They generate the client and use a mock server built from the same document. The backend then builds to match. The risk is the code slowly drifting from the file. So you still need a check that the real API matches the agreed document.

With code-first, the code is always the truth. The risk is that nobody reviews the contract, only the C# code. Saving `openapi.json` in the repo fixes that, because reviewers see the contract diff.

</details>

**Follow-ups:**
- How would the frontend work before the API exists? (Generate from the agreed document and mock the responses)
- Which did your team use, and why?

**Avoid saying:** "Design-first means writing Word documents about the API." The design is a machine-readable OpenAPI file.

### Q4. What data types cause trouble between C# and TypeScript?

**Say this first:** Dates, big numbers, enums and nulls. JSON has no date type, so a `DateTime` comes as a string. A `long` or `decimal` can lose precision in a JavaScript number. Enums travel as numbers unless you add a string converter. Nullable types match only if nullable reference types are on in C#.

<details>
<summary>Deeper answer</summary>

- **Dates:** a `DateTime` with no time zone is unclear. Use `DateTimeOffset`, or store UTC and send it with a `Z`. Some generators type dates as `string`, others turn them into `Date`. Check yours.
- **Numbers:** a JavaScript `number` holds whole numbers exactly only up to 2^53 - 1. A `bigint` ID from SQL Server above that loses digits. Money as `decimal` can also lose precision. Send such values as strings when exact digits matter.
- **Enums:** without `JsonStringEnumConverter`, Angular sees `1` and must know that `1` means `Active`.
- **Nulls and required:** with `<Nullable>enable</Nullable>`, `string` and `string?` produce different contracts. Without it, every reference type may look nullable.
- **Casing:** System.Text.Json in ASP.NET Core uses camelCase by default. The contract shows the real names, so the generator gets them right.

</details>

**Follow-ups:**
- How do you send a date-only value? (`DateOnly`, sent as `yyyy-MM-dd`. `System.Text.Json` supports it from .NET 7.)
- Why do some teams send IDs as strings?

**Avoid saying:** "TypeScript will convert the date string into a Date for me." The `HttpClient` does not convert types. An interface that says `Date` is just wrong at run time.

### Q5. Do you commit the generated client, or generate it during the build?

**Say this first:** Both are fine if the pipeline checks it. We commit it, because the pull request then shows exactly how the Angular side changes. The Azure DevOps build regenerates it and fails if the result is different.

<details>
<summary>Deeper answer</summary>

**Commit it:**
- Easy to review and easy to search.
- Developers can build the Angular app without running the API.
- Risk: someone forgets to regenerate. The pipeline check covers this.

**Generate on build:**
- Never out of date, and no noisy diffs.
- The Angular build needs the latest `openapi.json`, so the API and web builds are now linked.
- Harder to see in review what changed for the frontend.

Either way, never edit generated files. Put custom code in your own service that wraps the generated one.

</details>

**Follow-ups:**
- How would you share the client with three Angular apps? (Publish it as an npm package to an Azure Artifacts feed)
- What do you do with very large generated diffs?

**Avoid saying:** "We generate it once and then fix it by hand." Your fixes are lost at the next generation.

### Q6. Which tools have you used to generate clients, and how do they differ?

**Say this first:** NSwag and OpenAPI Generator are the common ones. NSwag is a .NET tool. It can create the OpenAPI document and also generate C# and TypeScript clients, including an Angular template. OpenAPI Generator supports many languages and has a `typescript-angular` generator, but it needs Java.

<details>
<summary>Deeper answer</summary>

- **NSwag:** settings live in an `nswag.json` file. You can run it from MSBuild or the command line. It is popular in .NET teams because one tool covers both sides.
- **OpenAPI Generator:** run through the npm package `@openapitools/openapi-generator-cli`. Large community and many generators.
- **Types only:** tools like `openapi-typescript` make interfaces but no services. You write the `HttpClient` calls yourself, with correct types.
- **Other Angular-focused tools,** such as `ng-openapi-gen` and Orval, also exist. Check that the tool you pick supports your OpenAPI version.

Whatever the tool, the generated services use Angular's `HttpClient`. So interceptors for auth, errors and correlation IDs still run.

</details>

**Follow-ups:**
- How do you set the base URL for the generated client per environment?
- How does a generated method get its name? (From the `operationId` in the document)

**Avoid saying:** "The generator calls the API to learn its shape." It reads the OpenAPI document, not the live API.

### Q7. How did you share contracts on .NET Framework, and what changed with modern .NET?

**Say this first:** On our Web API 2 project, Swashbuckle 5 made a Swagger 2.0 document. NSwag can generate a TypeScript client from it. In ASP.NET Core 9 and later, the built-in package can create the document at build time. So the pipeline does not need to run the API.

<details>
<summary>Deeper answer</summary>

Before Web API, WCF services shared a WSDL contract. Clients used "Add Service Reference" to generate a proxy. OpenAPI plays the same role for REST.

On .NET Framework, a common way to get the document in a pipeline was to start the site and download `/swagger/docs/v1`. In ASP.NET Core, you can produce it without starting a server. Use the Swashbuckle CLI, NSwag, or the build-time option in .NET 9 and later. Check the docs for the exact package and settings in your version.

During a move from Web API 2 to ASP.NET Core, keep the contract the same. Compare the old and the new `openapi.json`. Then the Angular client does not need to change at the same time.

</details>

**Follow-ups:**
- What is the difference between Swagger 2.0 and OpenAPI 3.0?
- How would you prove a migrated API has the same contract?

**Avoid saying:** "Swagger and OpenAPI are different products." OpenAPI is the specification. Swagger is the older name and a set of tools.

## Mistakes in real projects

1. **Editing generated files.** The next generation wipes the fix. Fix: wrap the generated service in your own service.
2. **Missing response types.** The action returns `IActionResult` with no `[ProducesResponseType]`. The generated method returns `any` or nothing useful. Fix: use `ActionResult<T>` or `TypedResults` and declare every status code.
3. **Nullable reference types off.** Every field becomes optional in TypeScript, so the compiler stops protecting you. Fix: turn on `<Nullable>enable</Nullable>` in the API project.
4. **Enum numbers in the contract.** Angular code has `if (status === 2)`. Fix: add `JsonStringEnumConverter`, so the generator makes string enums or string unions.
5. **No pipeline check.** The API changed, but the client was not regenerated. Fix: regenerate in Azure DevOps and run `git diff --exit-code`.

## Compare with

| | Hand-written TypeScript interfaces | Generated client from OpenAPI |
| --- | --- | --- |
| Effort to start | Low | A one-time setup |
| Catches a renamed field | No, fails at run time | Yes, fails at compile time |
| URLs and query strings | Written by hand in each service | Generated, one method per endpoint |
| Review of API changes | C# diff only | `openapi.json` diff shows the contract change |
| Good for | A tiny app or a quick prototype | Any app with more than a few endpoints |

## Where I used this

- In your project, are the Angular models written by hand? Name one bug caused by a mismatch.
- Which tool made your Swagger document on Web API 2? Could you generate a TypeScript client from it?
- Did you ever change an API in a way that broke the UI? How did you find out, and how fast?
- How would you add a contract check to your Azure DevOps pipeline?

## Remember this

- One OpenAPI document is the contract. Save it in the repo and review its diff.
- Generate Angular services and interfaces from it. Never edit generated files.
- Breaking: remove, rename, change type, new required input. Safe: new optional output field.
- Watch dates, big numbers, enums and nulls between C# and TypeScript.
- Regenerate in Azure DevOps and fail the build on any difference.
