# WCF vs Web API vs gRPC

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A company has an old WCF service for policy data. A new Angular app needs the same data. Angular cannot easily call a SOAP service from the browser. Another team wants fast calls between two internal .NET services.

So the team must pick a way to build services. WCF, Web API and gRPC all send data between programs. Each one fits a different job. Interviewers ask this to see if you can choose, and if you know how to move old WCF code to modern .NET.

## The idea in plain words

Think of three ways to send a document in India.

- **WCF** is a registered post office that handles every kind of mail. It supports speed post, courier and internal mail. It has many forms and rules. It is powerful but heavy.
- **Web API** is sending a WhatsApp message. Anyone with a phone can read it. It is simple and works everywhere.
- **gRPC** is a private pneumatic tube between two offices in the same building. It is very fast, but both ends need the same tube fitting.

**WCF** is a .NET Framework library for SOAP services over many transports. **Web API** is the ASP.NET way to build HTTP services, usually REST with JSON. **gRPC** is a fast RPC framework that uses HTTP/2 and Protocol Buffers.

An **RPC (remote procedure call)** means calling a method on another machine as if it were local. **Protocol Buffers (protobuf)** is a compact binary format. You describe messages in a `.proto` file.

## How it works

1. **WCF.** You write a C# interface with `[ServiceContract]`. WCF publishes a **WSDL**, which is an XML file that describes the service. Clients generate a proxy from it with "Add Service Reference" or `svcutil.exe`. Messages are SOAP XML by default. Transports include HTTP, TCP, named pipes and MSMQ.
2. **Web API.** You write a controller with actions for HTTP verbs like GET and POST. Clients send HTTP requests to URLs. Data is usually JSON. You can describe the API with **OpenAPI** (Swagger), a JSON file that lists every endpoint.
3. **gRPC.** You write a `.proto` file first. The build tool generates a C# base class for the server and a client class. Calls go over HTTP/2 as binary protobuf. gRPC supports four call types: unary (one request, one reply), server streaming, client streaming and two-way streaming.

```mermaid
flowchart LR
    B[Angular in browser] -->|JSON over HTTP| W[Web API]
    W -->|binary protobuf over HTTP/2| G[gRPC internal service]
    L[Old .NET Framework client] -->|SOAP over HTTP or TCP| F[WCF service]
    W -.->|WCF client package| F
```

Here is the quick picture:

| | WCF | Web API | gRPC |
| --- | --- | --- | --- |
| Message format | SOAP XML (also binary on TCP) | JSON, XML or others | Protobuf binary |
| Transport | HTTP, TCP, named pipes, MSMQ | HTTP/1.1, HTTP/2, HTTP/3 | HTTP/2 |
| Contract | C# interface, WSDL | Controllers, OpenAPI | `.proto` file |
| Browser can call it | Not easily | Yes | Only through gRPC-Web |
| Streaming | Limited | Limited (SignalR is better) | Built in |
| Runs on | .NET Framework (CoreWCF for modern .NET) | .NET Framework and modern .NET | Modern .NET (ASP.NET Core 3.0 and later) |

## Code you would write at work

The same "get customer" call in all three styles.

**WCF** (.NET Framework 4.x):

```csharp
[ServiceContract]
public interface ICustomerService
{
    [OperationContract]
    CustomerDto GetCustomer(int id); // exposed in the WSDL as a SOAP operation
}
```

**Web API** (ASP.NET Core 6 and later; Web API 2 looks almost the same with `ApiController`):

```csharp
[ApiController]
[Route("api/customers")]
public class CustomersController : ControllerBase
{
    private readonly ICustomerRepository _repo;
    public CustomersController(ICustomerRepository repo) => _repo = repo;

    [HttpGet("{id:int}")]
    public async Task<ActionResult<CustomerDto>> Get(int id)
    {
        var customer = await _repo.FindAsync(id);
        return customer is null ? NotFound() : Ok(customer); // HTTP status tells the client what happened
    }
}
```

**gRPC** starts with a `.proto` file:

```protobuf
syntax = "proto3";
option csharp_namespace = "Crm.Grpc";

service Customers {
  rpc GetCustomer (GetCustomerRequest) returns (CustomerReply);
}
message GetCustomerRequest { int32 id = 1; }       // field numbers, not names, go on the wire
message CustomerReply { int32 id = 1; string name = 2; }
```

Then the server class overrides the generated base (ASP.NET Core with `Grpc.AspNetCore`):

```csharp
public class CustomersService : Customers.CustomersBase
{
    public override Task<CustomerReply> GetCustomer(GetCustomerRequest request, ServerCallContext context)
    {
        // Real code reads SQL Server; kept short here.
        return Task.FromResult(new CustomerReply { Id = request.Id, Name = "Asha" });
    }
}
// Program.cs: builder.Services.AddGrpc(); app.MapGrpcService<CustomersService>();
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 3.5 | ASMX web services for SOAP. WCF arrives in 3.0. | "Before WCF, we had ASMX for SOAP only over HTTP." |
| .NET Framework 4.x | WCF for SOAP and TCP. Web API 2 for REST and JSON. Both can live in one IIS app. | "In our 4.6.1 app, Angular called Web API 2, and an old partner called a WCF endpoint." |
| ASP.NET Core 1.0 to 2.2 | Web API is part of ASP.NET Core MVC. No WCF server. | "Microsoft did not port WCF hosting to .NET Core." |
| ASP.NET Core 3.0 and later | gRPC support added (`Grpc.AspNetCore`). Microsoft suggests gRPC or Web API for new work instead of WCF. | "For service-to-service calls in modern .NET, gRPC is the usual WCF replacement." |
| .NET 7 to .NET 10 and later | gRPC JSON transcoding lets one gRPC service also answer REST calls. CoreWCF is an option for porting WCF code. Minimal APIs are another way to build HTTP APIs. | "With JSON transcoding, the same service serves gRPC and REST." |

## Interview questions

### Q1. What is the difference between WCF and Web API?

**Say this first:** WCF is a general framework for SOAP services over many transports, like HTTP, TCP and named pipes. Web API is only for HTTP services, usually REST with JSON. Web API is lighter and fits browsers and mobile apps. WCF fits enterprise SOAP clients and WS-* features.

<details>
<summary>Deeper answer</summary>

WCF supports WS-* standards. These include WS-Security for message-level security, WS-AtomicTransaction for distributed transactions and WS-ReliableMessaging. Web API uses plain HTTP features: verbs, status codes, headers and content negotiation. **Content negotiation** means the server picks JSON or XML based on the client's `Accept` header. WCF can do REST with `webHttpBinding`, but it is clumsy. Web API was built for it.

</details>

**Follow-ups:**
- Can WCF return JSON? (Yes, with `webHttpBinding`, but Web API is easier.)
- When would you still choose WCF today?

**Avoid saying:** "Web API is the new version of WCF." They are different tools for different jobs.

### Q2. What is gRPC, and why is it fast?

**Say this first:** gRPC is a framework for remote calls between services. It is fast because it sends small binary protobuf messages over HTTP/2. HTTP/2 can run many calls on one connection at once.

<details>
<summary>Deeper answer</summary>

Protobuf messages are smaller than JSON and quicker to read and write. HTTP/2 adds **multiplexing**, which means many requests share one TCP connection without waiting for each other. gRPC also generates strongly typed client and server code from the `.proto` file. Both sides use the same contract, so field mistakes show up at build time. It also supports streaming in both directions.

</details>

**Follow-ups:**
- What are the four types of gRPC calls?
- How do you add a field without breaking old clients? (Add a new field number; never reuse old numbers.)

**Avoid saying:** "gRPC is fast because it skips HTTP." It runs on HTTP/2.

### Q3. Can Angular call a gRPC service directly?

**Say this first:** Not directly. Browsers do not give JavaScript the low-level HTTP/2 control that gRPC needs. You use gRPC-Web with a proxy or middleware, or you put a REST API in front.

<details>
<summary>Deeper answer</summary>

In ASP.NET Core, the `Grpc.AspNetCore.Web` package adds gRPC-Web support with `app.UseGrpcWeb()`. gRPC-Web supports unary and server streaming calls, but not client or two-way streaming. A simpler choice is JSON transcoding (.NET 7 and later), which exposes the gRPC service as REST. Most teams keep REST for the browser and gRPC between back-end services.

</details>

**Follow-ups:**
- What would you use for real-time updates to the browser? (SignalR)
- What is gRPC JSON transcoding?

**Avoid saying:** "Yes, Angular HttpClient can call gRPC." It cannot speak native gRPC.

### Q4. How would you move a WCF service to modern .NET?

**Say this first:** First I list the bindings and WCF features the service uses. If clients must stay on SOAP, I port it to CoreWCF. If we control the clients, I rewrite it as Web API for external use or gRPC for internal service calls.

<details>
<summary>Deeper answer</summary>

Steps that work in practice:

1. Move business logic out of the service class into a plain class library. Then it does not depend on WCF.
2. Target .NET Standard 2.0 for that library, so both old and new apps can use it.
3. Build the new endpoint (CoreWCF, Web API or gRPC) on top of the same library.
4. Run old and new side by side. Move clients one by one.
5. Turn off the old endpoint when traffic drops to zero.

Features like MSMQ, WS-AtomicTransaction and duplex over HTTP need extra thought. CoreWCF may not support all of them. Check the CoreWCF docs for your bindings.

</details>

**Follow-ups:**
- What do you do about distributed transactions after leaving WCF?
- How do you keep both versions in sync during the move?

**Avoid saying:** "Just copy the code into a .NET 8 project." `System.ServiceModel` hosting does not exist there.

### Q5. When would you pick gRPC over REST?

**Say this first:** I pick gRPC for internal service-to-service calls where speed and strict contracts matter. I also pick it for streaming. I pick REST for public APIs and anything the browser calls.

<details>
<summary>Deeper answer</summary>

REST is easy to test with Postman or a browser, easy to cache and understood by every team. gRPC needs tooling to read the binary messages. Some load balancers and firewalls also need HTTP/2 support end to end. On Azure, check that your hosting (App Service, Container Apps or AKS) and any gateway in front support gRPC. Check the Azure docs for your service.

</details>

**Follow-ups:**
- How do you secure gRPC calls? (TLS and JWT bearer tokens in metadata)
- How do you handle deadlines and retries in gRPC?

**Avoid saying:** "gRPC is always better than REST." It is a trade-off.

### Q6. What is the difference between SOAP and REST?

**Say this first:** SOAP is a protocol with a strict XML envelope and a WSDL contract. REST is an architectural style that uses HTTP verbs, URLs and status codes. REST usually sends JSON and is lighter.

<details>
<summary>Deeper answer</summary>

SOAP always uses XML and usually HTTP POST. Errors come as SOAP faults. REST uses GET to read, POST to create, PUT or PATCH to update and DELETE to remove. Errors come as HTTP status codes like 404 and 500. SOAP has built-in standards for security and transactions. REST relies on HTTPS, OAuth and the application design.

</details>

**Follow-ups:**
- Is REST a protocol?
- What makes an API RESTful?

**Avoid saying:** "SOAP cannot use HTTPS." It can, and usually does.

### Q7. How does a .NET 8 app call an old WCF service?

**Say this first:** Use the WCF client packages from NuGet, such as `System.ServiceModel.Http`. Generate a proxy with the `dotnet-svcutil` tool or "Connected Services" in Visual Studio. Then call it like a normal async method.

<details>
<summary>Deeper answer</summary>

Modern .NET supports the client side of common bindings like `BasicHttpBinding` and `NetTcpBinding`. Not every WCF feature is there. Message security options are limited compared to .NET Framework. Check the package docs for the binding you need. Register the client so you create and close it correctly, since WCF channels are not like `HttpClient`.

</details>

**Follow-ups:**
- How do you set timeouts on the generated client?
- Would you wrap the WCF client behind an interface? Why?

**Avoid saying:** "Modern .NET cannot talk to WCF at all." The client works; only hosting is missing.

## Mistakes in real projects

1. **Using WCF for a browser-facing API.** The Angular team struggles with SOAP. Fix: put a Web API in front for the browser.
2. **Using gRPC for a public API.** Partners cannot test it with their usual tools. Fix: use REST or JSON transcoding for public APIs.
3. **Reusing a protobuf field number.** Old clients read the wrong data with no error. Fix: never reuse numbers; mark removed fields as `reserved`.
4. **Rewriting WCF and business logic at the same time.** Bugs come from both sides at once. Fix: move logic to a shared library first, then change the endpoint.
5. **Ignoring HTTP/2 in the network path.** gRPC calls fail behind an old proxy. Fix: check HTTP/2 support end to end before you choose gRPC.

## Compare with

| | Web API (REST) | gRPC |
| --- | --- | --- |
| Best for | Browsers, mobile apps, public APIs | Internal microservice calls |
| Contract | OpenAPI, written after or before | `.proto`, always first |
| Payload | JSON text | Protobuf binary |
| Easy to debug | Yes, with Postman or browser | Needs gRPC tools |
| Streaming | Not natural | Built in |

## Where I used this

- Did your 4.6.1 project have WCF, Web API 2 or both? Who called each one?
- Did you ever add a REST layer in front of an old SOAP service for Angular?
- Have you used gRPC or read about it for a migration plan? What would you move first?
- How did you test SOAP services: SoapUI, WCF Test Client or something else?

## Remember this

- WCF: SOAP, many transports, WS-* features, .NET Framework only for hosting.
- Web API: HTTP and JSON, best for browsers and public APIs.
- gRPC: HTTP/2 and protobuf, best for fast internal calls and streaming.
- Browsers need gRPC-Web or REST in front of gRPC.
- WCF to modern .NET: CoreWCF to keep SOAP, or rewrite to Web API or gRPC.
