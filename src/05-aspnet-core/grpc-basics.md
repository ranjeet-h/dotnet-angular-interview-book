# gRPC basics

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your Orders service calls the Inventory service 3,000 times a second to check stock. Both are your own .NET services inside the same Azure network. Each call is REST with JSON. JSON is text, so every call turns objects into long strings and back. The two teams also keep breaking each other, because a field name changed and nobody noticed until production.

For service-to-service calls, you want three things: small and fast messages, a strict contract both sides share, and ready-made client code. **gRPC** gives you all three.

## The idea in plain words

Think of a printed railway reservation form. Every field has a fixed box and a fixed number: box 1 is the train number, box 2 is the date. The clerk does not read labels. The clerk reads box numbers, so it is quick and nobody fills it wrong.

- The printed form is the **.proto file**, the contract.
- The box numbers are **field numbers** in the message.
- Filling the boxes in a compact code is **Protocol Buffers** (Protobuf), the binary format.
- The clerk who knows the form is the **generated client and server code**.

**gRPC** is a way for one service to call a method on another service as if it were a local method. It uses HTTP/2 to carry the call and Protocol Buffers to encode the data. **RPC** stands for remote procedure call, which means calling a function on another machine.

## How it works

1. You write a `.proto` file. It lists the **service** (the methods) and the **messages** (the data shapes). Each field has a number.
2. At build time, the `Grpc.Tools` package reads the `.proto` file and generates C# classes. You get a base class for the server and a client class for callers.
3. On the server, you inherit the generated base class and override the methods.
4. On the client, you create a **channel** (a long-lived connection to the server) and use the generated client. Calling `GetOrderAsync` looks like a normal method call.
5. The data travels as compact binary Protobuf over **HTTP/2**. HTTP/2 lets many calls share one TCP connection at the same time. This is called **multiplexing**.
6. Errors come back as a gRPC **status code**, such as `NotFound` or `DeadlineExceeded`, not as an HTTP status like 404.

gRPC has four kinds of calls:

| Kind | Client sends | Server sends | Example |
| --- | --- | --- | --- |
| Unary | One message | One message | Get one order |
| Server streaming | One message | Many messages | Watch order status changes |
| Client streaming | Many messages | One message | Upload many sensor readings, get one summary |
| Bidirectional streaming | Many messages | Many messages | Live chat between two services |

```mermaid
flowchart LR
    P[orders.proto] -->|Grpc.Tools at build time| G[Generated C# code]
    G --> S[Server: OrderService : OrderGrpc.OrderGrpcBase]
    G --> C[Client: OrderGrpc.OrderGrpcClient]
    C -->|HTTP/2 + Protobuf binary| S
```

## Code you would write at work

The contract, shared by both services (`Protos/orders.proto`):

```protobuf
syntax = "proto3";
option csharp_namespace = "Orders.Grpc";
package orders;

service OrderGrpc {
  rpc GetOrder (GetOrderRequest) returns (OrderReply);            // unary
  rpc WatchOrder (GetOrderRequest) returns (stream OrderReply);   // server streaming
}

message GetOrderRequest {
  int32 order_id = 1;
}

message OrderReply {
  int32 order_id = 1;
  string status = 2;
  int64 total_in_paise = 3; // whole numbers for money; never use double
}
```

Tell the build to generate server code (in the `.csproj`):

```xml
<ItemGroup>
  <!-- Use GrpcServices="Client" in the calling project -->
  <Protobuf Include="Protos\orders.proto" GrpcServices="Server" />
</ItemGroup>
```

The server (package `Grpc.AspNetCore`, ASP.NET Core 3.0 and later):

```csharp
public class OrderService : OrderGrpc.OrderGrpcBase
{
    private readonly AppDbContext _db;
    public OrderService(AppDbContext db) => _db = db; // normal DI works

    public override async Task<OrderReply> GetOrder(GetOrderRequest request, ServerCallContext context)
    {
        var order = await _db.Orders.FindAsync(new object[] { request.OrderId }, context.CancellationToken);
        if (order is null)
            throw new RpcException(new Status(StatusCode.NotFound, $"Order {request.OrderId} not found"));

        // snake_case in .proto becomes PascalCase in C#: order_id -> OrderId
        return new OrderReply { OrderId = order.OrderId, Status = order.Status, TotalInPaise = order.TotalInPaise };
    }
}

// Program.cs
builder.Services.AddGrpc();
app.MapGrpcService<OrderService>();
```

The client, registered with the gRPC client factory (package `Grpc.Net.ClientFactory`):

```csharp
builder.Services.AddGrpcClient<OrderGrpc.OrderGrpcClient>(o =>
{
    o.Address = new Uri(builder.Configuration["Services:Orders"]!); // reuses one channel
});

// In any class that needs it (primary constructor, C# 12 and .NET 8 or later)
public class CheckoutService(OrderGrpc.OrderGrpcClient orders)
{
    public async Task<string> GetStatusAsync(int id)
    {
        // A deadline stops the call if the server is too slow
        var reply = await orders.GetOrderAsync(
            new GetOrderRequest { OrderId = id },
            deadline: DateTime.UtcNow.AddSeconds(3));
        return reply.Status;
    }
}
```

Reading a server stream:

```csharp
using var call = orders.WatchOrder(new GetOrderRequest { OrderId = id });
await foreach (var update in call.ResponseStream.ReadAllAsync(ct))
{
    Console.WriteLine($"Order {update.OrderId} is now {update.Status}");
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | No built-in gRPC. Microsoft's RPC choice was WCF (SOAP, net.tcp). The old `Grpc.Core` library (native C core) worked on Framework, but it is deprecated and its support has ended. `Grpc.Net.Client` can work on Framework with `WinHttpHandler`, but only on newer Windows versions; check the docs. | "On .NET Framework we used WCF for service calls. gRPC is the modern replacement for many WCF uses." |
| ASP.NET Core 3.0 | gRPC built into ASP.NET Core with `Grpc.AspNetCore`, a fully managed version. Client: `Grpc.Net.Client`. | "gRPC became a first-class part of ASP.NET Core in 3.0." |
| .NET 5 and 6 | Speed improvements. gRPC-Web support (`Grpc.AspNetCore.Web`) for browsers. Client-side load balancing in `Grpc.Net.Client`. | "Browsers call gRPC through gRPC-Web." |
| .NET 7 | gRPC JSON transcoding (`Microsoft.AspNetCore.Grpc.JsonTranscoding`). One gRPC service can also serve REST and JSON. | "With JSON transcoding, one service answers both gRPC and REST callers." |
| .NET 8 to 10 and later | Same model. gRPC works with Native AOT in .NET 8 and later. | "The basics are stable. The main changes are speed and AOT support." |
| Azure | Works on Azure Kubernetes Service and Azure Container Apps (set the ingress transport to HTTP/2). Check the current Azure docs before you use App Service for gRPC. | "On Azure we ran gRPC services in Container Apps." |

## Interview questions

### Q1. What is gRPC, and how is it different from REST?

**Say this first:** gRPC is a framework for calling methods on another service. It uses HTTP/2 and binary Protocol Buffers, with a strict contract in a `.proto` file. REST usually uses JSON over HTTP/1.1, with URLs and verbs. gRPC is faster and has a strict contract, but browsers cannot call it directly.

<details>
<summary>Deeper answer</summary>

| | gRPC | REST with JSON |
| --- | --- | --- |
| Contract | `.proto` file, required | OpenAPI, optional |
| Format | Binary Protobuf, small | Text JSON, larger |
| Transport | HTTP/2 | Usually HTTP/1.1 or HTTP/2 |
| Streaming | Four call types built in | Not built in |
| Browser support | Needs gRPC-Web or transcoding | Works everywhere |
| Easy to read and test | Needs tools | Browser, Postman, curl |

Use gRPC for internal service-to-service calls with high traffic. Use REST for public APIs and for browser clients like Angular.

</details>

**Follow-ups:**
- When would you not use gRPC?
- Can an Angular app call a gRPC service?

**Avoid saying:** "gRPC replaces REST everywhere." Public and browser APIs are still mostly REST.

### Q2. What is a .proto file, and why are field numbers important?

**Say this first:** The `.proto` file is the contract. It defines services, methods and messages. Each field has a number, and that number, not the name, is what goes on the wire. So you must never change or reuse a field number once it is in use.

<details>
<summary>Deeper answer</summary>

Safe changes:

- Add a new field with a new number. Old clients ignore it.
- Rename a field. The number stays the same, so the data still matches. Code that uses the old name must change.

Breaking changes:

- Change a field's number or type.
- Reuse a number from a deleted field.

When you delete a field, mark its number as reserved so nobody reuses it:

```protobuf
message OrderReply {
  reserved 4;        // was "discount"; never reuse this number
  int32 order_id = 1;
}
```

In proto3, a sender may leave any field out. A missing number reads as its default value: 0, empty string or false.

Sometimes you must know "not set" from 0. Then mark the field with the `optional` keyword. The C# class gets a `Has...` property, such as `HasDiscount`. Another choice is a wrapper type like `google.protobuf.Int32Value`, which becomes `int?` in C#.

</details>

**Follow-ups:**
- How do you share the .proto file between teams?
- How do you tell "not set" from 0 in proto3?

**Avoid saying:** "Field names are what matter." Only numbers go on the wire.

### Q3. What are the four types of gRPC calls?

**Say this first:** Unary is one request and one response, like a normal method. Server streaming sends one request and gets many responses. Client streaming sends many requests and gets one response. Bidirectional streaming lets both sides send many messages at the same time.

<details>
<summary>Deeper answer</summary>

Streaming uses one HTTP/2 stream for the whole conversation. In C#, you read a stream with `ResponseStream.ReadAllAsync()` and an `await foreach`. You write to a stream with `RequestStream.WriteAsync(...)`, then `CompleteAsync()` when done. Server streaming is good for progress updates or live prices. Long-lived streams need care with load balancers and timeouts.

</details>

**Follow-ups:**
- Which call type would you use for a progress bar from another service?
- How do you cancel a stream?

**Avoid saying:** "gRPC is only request and response." Streaming is one of its main strengths.

### Q4. How do you handle errors and timeouts in gRPC?

**Say this first:** The server throws an `RpcException` with a gRPC status code, like `NotFound` or `InvalidArgument`. The client catches `RpcException` and checks `StatusCode`. For timeouts I set a **deadline** on every call, so the client stops waiting after a fixed time.

<details>
<summary>Deeper answer</summary>

gRPC has its own status codes. Common ones are `OK`, `InvalidArgument`, `NotFound`, `PermissionDenied`, `Unauthenticated`, `Unavailable` and `DeadlineExceeded`. The HTTP status is 200 even when the gRPC call fails. The real result is in a trailer called `grpc-status`.

A deadline is passed to the server too, through `ServerCallContext.CancellationToken`. So pass that token to EF Core and `HttpClient`, and the server stops work the client no longer waits for. Retries can be set up in the channel's service config for codes like `Unavailable`.

</details>

**Follow-ups:**
- What is the difference between a deadline and a timeout?
- Which status codes are safe to retry?

**Avoid saying:** "We return 404 from a gRPC method." gRPC uses its own status codes inside the response.

### Q5. Can a browser or an Angular app call gRPC?

**Say this first:** Not directly. Browsers do not give JavaScript the control over HTTP/2 that gRPC needs. The two options are gRPC-Web, which needs a small proxy or middleware, and JSON transcoding, which exposes the same service as REST.

<details>
<summary>Deeper answer</summary>

**gRPC-Web** in ASP.NET Core:

```csharp
app.UseGrpcWeb();
app.MapGrpcService<OrderService>().EnableGrpcWeb();
```

The Angular app then uses a gRPC-Web client library. gRPC-Web supports unary and server streaming, but not client or bidirectional streaming.

**JSON transcoding** (.NET 7 and later) maps gRPC methods to REST URLs with `google.api.http` annotations in the `.proto`. Angular calls normal REST with `HttpClient`. For most Angular apps, a REST API is still the simplest choice.

</details>

**Follow-ups:**
- What are the limits of gRPC-Web?
- Would you use gRPC between Angular and your API?

**Avoid saying:** "Angular can call gRPC like any other API." It needs gRPC-Web or transcoding.

### Q6. Is gRPC a replacement for WCF?

**Say this first:** For many uses, yes. Microsoft suggests gRPC for new service-to-service calls that used to be WCF. Both have a contract and generated clients. gRPC is cross-platform and runs on modern .NET. WCF server is not part of .NET Core, though CoreWCF exists for migrations.

<details>
<summary>Deeper answer</summary>

| WCF idea | gRPC idea |
| --- | --- |
| `[ServiceContract]`, `[OperationContract]` | `service` and `rpc` in `.proto` |
| `[DataContract]`, `[DataMember(Order = 1)]` | `message` with field numbers |
| net.tcp binding | HTTP/2 |
| Duplex callbacks | Bidirectional streaming |

WCF features with no simple gRPC match include distributed transactions and many SOAP WS-* standards. If partners need SOAP, gRPC is not an option. Then CoreWCF, or keeping WCF on .NET Framework, is the path.

</details>

**Follow-ups:**
- What is CoreWCF?
- How would you move a WCF service to .NET 8?

**Avoid saying:** "gRPC is just WCF with a new name." They are different technologies with a similar goal.

### Q7. How do you create and reuse gRPC channels?

**Say this first:** A channel is a long-lived HTTP/2 connection to the server, and it is expensive to create. So I reuse it. The easiest way is `AddGrpcClient`, which manages channels for me, like `IHttpClientFactory` does for `HttpClient`.

<details>
<summary>Deeper answer</summary>

Without the factory:

```csharp
// Create once and reuse: GrpcChannel is thread-safe
private static readonly GrpcChannel Channel = GrpcChannel.ForAddress("https://inventory.internal");
var client = new InventoryGrpc.InventoryGrpcClient(Channel); // clients are cheap
```

One HTTP/2 connection has a limit on how many calls run at once, often 100 streams. Under heavy load, set `SocketsHttpHandler.EnableMultipleHttp2Connections = true` so the channel opens more connections. HTTP/2 also keeps one connection to one server. So a normal layer-4 load balancer sends all calls to one instance. Use client-side load balancing or a layer-7 proxy.

</details>

**Follow-ups:**
- Why does gRPC need special care with load balancers?
- Is a gRPC client thread-safe?

**Avoid saying:** "Create a new channel for each call." That is slow and wastes connections, like `new HttpClient()` per call.

### Q8. How do you add authentication and logging to a gRPC service?

**Say this first:** gRPC runs on ASP.NET Core, so authentication and `[Authorize]` work as usual. The client sends the token as metadata, which is an HTTP header. For shared work like logging and error mapping, I write an **interceptor**.

<details>
<summary>Deeper answer</summary>

An **interceptor** is code that runs around every gRPC call, like a filter or middleware for gRPC.

```csharp
public class LoggingInterceptor(ILogger<LoggingInterceptor> logger) : Interceptor
{
    public override async Task<TResponse> UnaryServerHandler<TRequest, TResponse>(
        TRequest request, ServerCallContext context,
        UnaryServerMethod<TRequest, TResponse> continuation)
    {
        logger.LogInformation("gRPC call {Method}", context.Method);
        return await continuation(request, context);
    }
}

// Program.cs
builder.Services.AddGrpc(o => o.Interceptors.Add<LoggingInterceptor>());
```

On the client, pass the token in `Metadata`, for example `{ "Authorization", $"Bearer {token}" }`. Each call type has its own method to override, such as `ServerStreamingServerHandler`.

</details>

**Follow-ups:**
- What is the difference between an interceptor and middleware?
- How does one service pass the user's token to the next?

**Avoid saying:** "gRPC needs its own security system." It uses the normal ASP.NET Core authentication.

## Mistakes in real projects

1. **Reusing or changing field numbers.** Old clients read wrong data with no error. Fix: never change numbers; use `reserved` for deleted fields.
2. **Using `double` for money.** Rounding errors appear in totals. Fix: use `int64` in paise, or a string, or a decimal message.
3. **No deadline on calls.** A slow service holds threads in every caller. Fix: set a deadline on every call and pass the cancellation token on.
4. **Normal load balancer in front of HTTP/2.** All traffic goes to one instance. Fix: use a layer-7 proxy or client-side load balancing.
5. **gRPC for a public API used by browsers.** Partners and Angular cannot call it easily. Fix: REST outside, gRPC inside, or JSON transcoding.

## Compare with

| | gRPC | REST (Web API) | WCF |
| --- | --- | --- | --- |
| Runs on | .NET Core 3.0+ and many languages | Everywhere | .NET Framework (CoreWCF for modern .NET) |
| Contract | `.proto` | OpenAPI (optional) | WSDL and C# contracts |
| Format | Binary Protobuf | JSON | XML (SOAP) or binary |
| Browser friendly | No (needs gRPC-Web) | Yes | No |
| Best for | Internal, fast service calls | Public APIs, Angular apps | Old enterprise systems |

## Where I used this

- Does your project have WCF services today? Which ones would be good gRPC candidates?
- Which two of your services talk to each other the most? Would binary messages help?
- How do your teams share API contracts today, and how do they catch breaking changes?
- Have you run into HTTP/2 or load balancer issues in Azure?

## Remember this

- gRPC = HTTP/2 + Protocol Buffers + a `.proto` contract + generated code.
- Never change or reuse field numbers. Use `reserved`.
- Four call types: unary, server streaming, client streaming, bidirectional.
- Always set a deadline. Errors are `RpcException` with a gRPC status code.
- Browsers need gRPC-Web or JSON transcoding. Use gRPC inside, REST outside.
