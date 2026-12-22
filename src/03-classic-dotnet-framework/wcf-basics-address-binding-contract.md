# WCF basics: address, binding, contract

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A company has three kinds of callers for one "Get claim status" service. A Java partner wants SOAP over HTTPS. The internal .NET billing system on the same network wants the fastest call possible. A night batch job wants to drop requests in a queue and go home.

With ASMX, you could serve only SOAP over HTTP. You would write the other two by hand. **WCF (Windows Communication Foundation)** lets you write the service once and expose it in many ways, only by changing configuration. Many .NET Framework code bases in Indian service companies still run WCF services, so interviewers ask about the basics.

## The idea in plain words

Think of a courier office that sends the same parcel in different ways.

- **Address:** where to deliver. "Flat 302, Shanti Apartments, Pune 411001".
- **Binding:** how to deliver. By speed post, by a local bike courier, or by a goods train. Each way has its own speed, cost and safety.
- **Contract:** what is inside and what the receiver must sign. "One parcel, two documents, sign here."

These three together make one **endpoint**: where, how and what. One parcel office can offer many endpoints for the same goods.

**WCF** is the .NET Framework library for building services that talk over HTTP, TCP, named pipes or message queues. Each way to reach a service is an **endpoint**, made of an **A**ddress, a **B**inding and a **C**ontract. People call this the **ABC of WCF**.

## How it works

1. **Contract (what).** You write a C# interface with `[ServiceContract]`. Each method that clients can call gets `[OperationContract]`. Data classes get `[DataContract]`, and each field to send gets `[DataMember]`.
2. **Service class.** A class implements the interface. This is your business code.
3. **Binding (how).** You pick a binding. It sets the transport (HTTP, TCP, pipes, MSMQ), the encoding (text XML, binary, JSON) and the security.
4. **Address (where).** You give a URL, like `http://server/ClaimService.svc` or `net.tcp://server:808/ClaimService`.
5. **Host.** Something must run the service and listen on the address. That can be IIS, WAS, a Windows service or a console app.
6. **Metadata.** You turn on a metadata endpoint, so clients can download the WSDL and generate a proxy.
7. **Client.** The client uses the same contract and a matching binding and address. It calls through a generated proxy (`ClientBase<T>`) or a `ChannelFactory<T>`.

```mermaid
flowchart LR
    subgraph Host[Host: IIS or Windows service]
        S[ClaimService class implements IClaimService]
        E1["Endpoint 1: http://.../basic, BasicHttpBinding, IClaimService"]
        E2["Endpoint 2: net.tcp://...:808/claims, NetTcpBinding, IClaimService"]
        M["Metadata endpoint: mex"]
    end
    J[Java partner] --> E1
    N[Internal .NET app] --> E2
    E1 --> S
    E2 --> S
```

**The common bindings:**

| Binding | Transport and encoding | Default security | Use it for |
| --- | --- | --- | --- |
| `BasicHttpBinding` | HTTP, SOAP 1.1, text XML | None | Java, PHP, old ASMX clients |
| `BasicHttpsBinding` (4.5 and later) | HTTPS, SOAP 1.1 | Transport (HTTPS) | Same, but secure by default |
| `WSHttpBinding` | HTTP, SOAP 1.2, WS-* standards | Message security | Partners who need WS-Security or transactions |
| `WSDualHttpBinding` | HTTP, two-way | Message security | Server calling the client back (duplex) |
| `NetTcpBinding` | TCP, binary | Transport, Windows | Fast .NET-to-.NET calls inside a network |
| `NetNamedPipeBinding` | Named pipes, binary | Transport | Two processes on the same machine |
| `NetMsmqBinding` | MSMQ queue | Transport | Offline and queued work |
| `WebHttpBinding` | HTTP, no SOAP; XML or JSON | None | REST-style calls with `[WebGet]` and `[WebInvoke]` |

**Hosting options:**

| Host | Protocols | Starts when | Notes |
| --- | --- | --- | --- |
| IIS (`.svc` file) | HTTP and HTTPS | First request | Recycling and health checks for free |
| WAS (IIS 7 and later) | HTTP, TCP, pipes, MSMQ | First message | IIS-style hosting for non-HTTP bindings |
| Windows service | Any | Windows starts | You write `ServiceHost.Open()` in `OnStart` |
| Console or WinForms (self-host) | Any | You run it | Good for tests and tools |

## Code you would write at work

The contract and the service (WCF on .NET Framework 4.x):

```csharp
[ServiceContract(Namespace = "http://contoso.com/claims/2024")] // versioned namespace
public interface IClaimService
{
    [OperationContract]
    [FaultContract(typeof(ClaimFault))]           // the only error type clients should see
    ClaimStatus GetStatus(string claimNumber);
}

[DataContract]
public class ClaimStatus
{
    [DataMember] public string ClaimNumber { get; set; }
    [DataMember] public string Status { get; set; }
    [DataMember] public decimal ApprovedAmount { get; set; }
    // No [DataMember] here, so this never leaves the server
    public string InternalNotes { get; set; }
}

public class ClaimService : IClaimService
{
    public ClaimStatus GetStatus(string claimNumber)
    {
        var claim = ClaimRepository.Find(claimNumber);
        if (claim == null)
            throw new FaultException<ClaimFault>(new ClaimFault { Code = "NOT_FOUND" }, "Claim not found.");
        return claim.ToStatus();
    }
}
```

Two endpoints for one service, in web.config:

```xml
<system.serviceModel>
  <services>
    <service name="Claims.ClaimService" behaviorConfiguration="claimBehavior">
      <!-- For partners: SOAP over HTTPS -->
      <endpoint address="basic" binding="basicHttpsBinding" contract="Claims.IClaimService" />
      <!-- For internal .NET apps: binary over TCP (needs WAS or a Windows service host) -->
      <endpoint address="net.tcp://claims01:808/ClaimService" binding="netTcpBinding"
                contract="Claims.IClaimService" />
      <!-- Lets clients download the WSDL and generate a proxy -->
      <endpoint address="mex" binding="mexHttpsBinding" contract="IMetadataExchange" />
    </service>
  </services>
  <behaviors>
    <serviceBehaviors>
      <behavior name="claimBehavior">
        <serviceMetadata httpsGetEnabled="true" />
        <serviceDebug includeExceptionDetailInFaults="false" /> <!-- true only on a dev machine -->
      </behavior>
    </serviceBehaviors>
  </behaviors>
</system.serviceModel>
```

Self-hosting in a Windows service:

```csharp
public partial class ClaimWindowsService : ServiceBase
{
    private ServiceHost _host;

    protected override void OnStart(string[] args)
    {
        _host = new ServiceHost(typeof(ClaimService)); // endpoints come from App.config
        _host.Open();
    }

    protected override void OnStop()
    {
        _host?.Close();
    }
}
```

Calling the service the safe way. Do not wrap a WCF client in `using`:

```csharp
var client = new ClaimServiceClient("BasicHttpsBinding_IClaimService"); // generated proxy
try
{
    var status = client.GetStatus("CLM-2024-0091");
    client.Close();   // polite close: may throw if the channel is broken
}
catch (FaultException<ClaimFault> ex)
{
    Log.Warn("Service fault: " + ex.Detail.Code);
    client.Abort();   // a faulted channel cannot be closed, only aborted
}
catch (CommunicationException) { client.Abort(); throw; }
catch (TimeoutException) { client.Abort(); throw; }
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 3.0 and 3.5 | WCF arrives, with the ABC model, all main bindings and long XML config. 3.5 adds `WebHttpBinding`, `[WebGet]` and JSON. | "WCF came in .NET 3.0 to unify ASMX, Remoting, Enterprise Services and MSMQ." |
| .NET Framework 4.0 | Simpler config: default endpoints, default bindings per scheme, and `.svc`-less activation. | "From 4.0, a service works with almost no config, using BasicHttpBinding over HTTP." |
| .NET Framework 4.5 to 4.8.x | `BasicHttpsBinding`, `NetHttpBinding` with WebSockets, async operations with `Task`, config tooltips and validation. | "On 4.5 and later we wrote async operation contracts with `Task<T>`." |
| .NET Core and .NET 5 to 10 and later | No WCF server in the box. Client packages `System.ServiceModel.*` support the main bindings. The open-source **CoreWCF** project brings WCF services to modern .NET; it reached 1.0 in 2022. Microsoft suggests gRPC or REST for new services. | "To move a WCF service, we either port it to CoreWCF, or rewrite it as gRPC or a Web API." |

On Azure, App Service accepts only HTTP and HTTPS traffic. So `NetTcpBinding` needs a VM, a container host or Azure Relay. Check the Azure docs for your setup.

## Interview questions

### Q1. What is WCF, and what are its ABCs?

**Say this first:** WCF is Microsoft's framework for building services in .NET Framework. Every endpoint has three parts. The Address says where the service is. The Binding says how to talk to it. The Contract says what it can do. You can expose one service on several endpoints by changing only config.

<details>
<summary>Deeper answer</summary>

- **Address:** a URI with a scheme, like `http`, `https`, `net.tcp`, `net.pipe` or `net.msmq`.
- **Binding:** a ready set of transport, encoding and security settings, like `BasicHttpBinding` or `NetTcpBinding`.
- **Contract:** the `[ServiceContract]` interface with `[OperationContract]` methods, plus the `[DataContract]` types.

A **behavior** is a fourth piece that people mention. It changes how the service runs, without changing the contract. Examples are metadata, debug details, throttling and instance mode.

</details>

**Follow-ups:**
- What is an endpoint?
- What is a behavior in WCF?

**Avoid saying:** "ABC means API, Backend and Client."

### Q2. What is the difference between BasicHttpBinding, WSHttpBinding and NetTcpBinding?

**Say this first:** `BasicHttpBinding` is SOAP 1.1 over HTTP with no security by default, so any platform can call it, like ASMX. `WSHttpBinding` is SOAP 1.2 with WS-* standards, and message security on by default. `NetTcpBinding` uses binary over TCP. It is the fastest, but works only between WCF clients and services.

<details>
<summary>Deeper answer</summary>

Pick by caller:

- Java, PHP or an old system: `BasicHttpBinding`, with HTTPS (`BasicHttpsBinding` in 4.5 and later).
- A partner that needs WS-Security, reliable sessions or transactions: `WSHttpBinding`.
- .NET apps inside the same network: `NetTcpBinding`.
- Two processes on one machine: `NetNamedPipeBinding`.
- A browser or Angular app: `WebHttpBinding`, but a Web API is the better choice.

`WSHttpBinding` message security makes each message bigger and slower. Many teams use transport security (HTTPS) instead.

</details>

**Follow-ups:**
- Which binding would you use for a service and client on the same machine?
- Which bindings support duplex calls? (`WSDualHttpBinding`, `NetTcpBinding`, `NetNamedPipeBinding`)

**Avoid saying:** "NetTcpBinding works with any client because TCP is standard." Its binary SOAP format is WCF-only.

### Q3. What are the ways to host a WCF service?

**Say this first:** IIS for HTTP services, with a `.svc` file. WAS, which lets IIS host TCP, named pipe and MSMQ endpoints too. A Windows service with `ServiceHost`, which starts with the machine. And self-hosting in a console or desktop app, mainly for tests.

<details>
<summary>Deeper answer</summary>

IIS and WAS start the service on the first message, and recycle it if it crashes. A Windows service is always on and works with any binding, but you handle crashes and logging yourself.

For a Windows service, open the `ServiceHost` in `OnStart` and close it in `OnStop`. Watch the `Faulted` event on the host, so you can log it and open a new one.

On Azure, an IIS-hosted HTTP service can run on App Service. A TCP service needs a VM or a container.

</details>

**Follow-ups:**
- What is the `.svc` file, and what is in it? (a `@ServiceHost` directive that names the service class)
- What is `.svc`-less activation? (`serviceActivations` in config, .NET 4.0 and later)

**Avoid saying:** "WCF services can be hosted only in IIS." That was ASMX.

### Q4. What is a DataContract? How is it different from Serializable?

**Say this first:** `[DataContract]` marks a class for WCF's `DataContractSerializer`. Only members with `[DataMember]` are sent, so you choose exactly what leaves the server. `[Serializable]` sends all fields, including private ones, unless you mark them `[NonSerialized]`.

<details>
<summary>Deeper answer</summary>

`DataContract` is **opt-in**: nothing is sent unless you mark it. That is safer and gives stable contracts. Useful `[DataMember]` options:

- `Name`: a different name on the wire.
- `Order`: the order of elements in the XML.
- `IsRequired`: the client must send it.

Since .NET 3.5 SP1, a plain class without attributes also works, with all public members sent. But explicit contracts are clearer. For versioning, add new members at the end and do not rename old ones. `IExtensibleDataObject` keeps unknown fields that a newer client sends.

</details>

**Follow-ups:**
- What is `KnownType` used for? (sending a derived class where the contract says the base class)
- What is a `MessageContract`?

**Avoid saying:** "DataContract and Serializable are the same."

### Q5. How do you handle errors in WCF?

**Say this first:** I throw `FaultException<T>` with a fault class declared by `[FaultContract]` on the operation. The client gets a typed SOAP fault and can catch it. Normal .NET exceptions become a generic fault, and they also put the channel into a faulted state on sessionful bindings.

<details>
<summary>Deeper answer</summary>

`includeExceptionDetailInFaults="true"` sends full exception details to the client. Use it only on a dev machine, because it leaks stack traces. For central error handling, implement `IErrorHandler` and add it through a service behavior. It can log every error and turn it into a clean fault.

On the client, catch `FaultException<T>` first, then `FaultException`, then `CommunicationException` and `TimeoutException`. After a communication error, call `Abort()`, not `Close()`.

</details>

**Follow-ups:**
- What is `IErrorHandler`?
- What does a faulted channel mean?

**Avoid saying:** "Just throw an exception; WCF sends it to the client." The client gets a vague fault, or the channel breaks.

### Q6. Why should you not use a WCF client inside a using block?

**Say this first:** `Dispose` on a WCF client calls `Close`. If the channel is faulted, `Close` throws a new exception. That new exception hides the real error from inside the block. So call `Close()` in `try`, and call `Abort()` in `catch`.

<details>
<summary>Deeper answer</summary>

`Close` is a polite shutdown. It may talk to the server, so it can fail or time out. `Abort` drops the channel at once and never throws. The pattern: call the operation, then `Close()`; on `CommunicationException` or `TimeoutException`, `Abort()`.

Many teams wrap this in a small helper method, so every call follows the same pattern. With `ChannelFactory<T>`, cast the channel to `ICommunicationObject` to call `Close` or `Abort`.

</details>

**Follow-ups:**
- What is the difference between a generated proxy and `ChannelFactory<T>`?
- Should you cache a `ChannelFactory`? (yes, it is costly to create; channels are cheap)

**Avoid saying:** "using is always the right way to dispose objects." WCF clients are the famous exception.

### Q7. What is the mex endpoint? Why can a client not add a service reference?

**Say this first:** A mex endpoint is a metadata exchange endpoint with the `IMetadataExchange` contract. It gives clients the WSDL, so tools can generate a proxy. If "Add Service Reference" fails, metadata is often turned off. You need `serviceMetadata` in the behavior, and a mex endpoint or `httpGetEnabled`.

<details>
<summary>Deeper answer</summary>

Two ways to publish metadata:

- `httpGetEnabled="true"` (or `httpsGetEnabled`) gives the WSDL at `?wsdl`.
- A mex endpoint with `mexHttpBinding`, `mexHttpsBinding` or `mexTcpBinding` gives it through WS-MetadataExchange.

Other common causes: the `service name` does not match the class's full name, or the client tool does not support the binding. A bad HTTPS certificate also stops it. Many teams turn metadata off in production and share the WSDL file instead.

</details>

**Follow-ups:**
- What tools generate a WCF proxy? (Add Service Reference, `svcutil.exe`, `dotnet-svcutil`)
- How do you test a WCF service quickly? (WCF Test Client, SoapUI, or Postman with a raw SOAP body)

**Avoid saying:** "WCF services always publish WSDL by default." Metadata must be turned on.

### Q8. You get "The maximum message size quota for incoming messages (65536) has been exceeded". What do you do?

**Say this first:** The default `maxReceivedMessageSize` is 64 KB. The response is bigger than that. I raise it on the receiving side's binding, often the client, and raise the matching `readerQuotas` if needed. But first I check if we can page the data instead.

<details>
<summary>Deeper answer</summary>

```xml
<bindings>
  <basicHttpBinding>
    <!-- Raised on purpose for the monthly report; keep limits as low as possible -->
    <binding name="largeReports" maxReceivedMessageSize="10485760">
      <readerQuotas maxArrayLength="10485760" maxStringContentLength="10485760" />
    </binding>
  </basicHttpBinding>
</bindings>
```

The endpoint must use this binding with `bindingConfiguration="largeReports"`. Limits are there to stop denial-of-service attacks, so do not set them to the maximum everywhere. For files, consider streaming (`transferMode="Streamed"`) or a separate download.

</details>

**Follow-ups:**
- What are the default timeouts? (`sendTimeout` is 1 minute, `receiveTimeout` is 10 minutes)
- What is WCF throttling?

**Avoid saying:** "Set every limit to `2147483647`." It removes protection against huge messages.

## Mistakes in real projects

1. **Wrapping clients in `using`.** Real errors are lost when `Close` throws. Fix: `Close()` in `try`, `Abort()` in `catch`.
2. **`includeExceptionDetailInFaults="true"` in production.** Stack traces leak to callers. Fix: keep it false and use `FaultContract` plus `IErrorHandler` for logging.
3. **Creating a new `ChannelFactory` for every call.** It is slow under load. Fix: create the factory once and reuse it; create channels per call.
4. **`BasicHttpBinding` over plain HTTP for partner data.** Data travels as clear text. Fix: HTTPS with `BasicHttpsBinding`, or transport security.
5. **Changing contracts in place.** Old clients break. Fix: add operations and data members; version the namespace for breaking changes.

## Compare with

| | WCF | ASMX | Web API 2 |
| --- | --- | --- | --- |
| Main style | SOAP; REST with `WebHttpBinding` | SOAP | REST |
| Transports | HTTP, TCP, pipes, MSMQ | HTTP | HTTP |
| Hosting | IIS, WAS, Windows service, self-host | IIS | IIS, OWIN self-host |
| Configuration | Heavy XML or code | Light | Light, code first |
| On modern .NET | CoreWCF, or rewrite as gRPC or REST | Not available | Rewrite as ASP.NET Core Web API |

## Where I used this

- Did your project host or call WCF services? Which bindings did they use, and why?
- Where were they hosted: IIS, a Windows service or something else?
- Did you hit message size, timeout or faulted-channel errors? How did you fix them?
- Did you move any WCF service to Web API, gRPC or CoreWCF? What was the hardest part?

## Remember this

- Endpoint = Address (where) + Binding (how) + Contract (what).
- `BasicHttpBinding` for any platform, `WSHttpBinding` for WS-*, `NetTcpBinding` for fast .NET-to-.NET.
- Host in IIS, WAS, a Windows service or self-host. App Service is HTTP only.
- Errors: `FaultException<T>` with `[FaultContract]`. Clients: `Close` in `try`, `Abort` in `catch`.
- Modern .NET has no WCF server; use CoreWCF, gRPC or Web API.
