# SOAP, WSDL, UDDI and ASMX web services

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your .NET app must get policy details from an insurance company's system. That system runs on Java. Another partner runs on an old mainframe. Before REST and JSON became normal, systems needed one shared way to call each other over the network, no matter which language they used.

**SOAP web services** were that shared way. Many banks, insurers, government systems and older ERP systems in India still expose SOAP services. So a .NET developer still meets them, either as old ASMX services in the code base or as partner APIs to call. Interviewers ask about them to check your basics and your legacy experience.

## The idea in plain words

Think of sending a parcel by India Post with a fixed form.

- The parcel box with its fixed label format is the **SOAP envelope**. Every parcel uses the same layout, so any post office can handle it.
- The printed booklet that lists what you can send, the address and the form fields is the **WSDL**.
- The big directory where you look up which company offers which service is **UDDI**.
- The post office counter in your own building that accepts these parcels is an **ASMX web service**.

A **web service** is code that other programs call over the network, using standard formats. **SOAP** is an XML message format for these calls. **WSDL** (Web Services Description Language) is an XML file that describes a SOAP service. **UDDI** (Universal Description, Discovery and Integration) is a directory standard for finding services. **ASMX** is the classic ASP.NET way to build SOAP services, with `.asmx` files.

## How it works

1. **The service publishes a WSDL.** For ASMX, you get it at `Service.asmx?wsdl`. It lists the operations, the input and output types, and the URL.
2. **The client makes a proxy from the WSDL.** A **proxy** is a generated class with one method per operation. In Visual Studio, you use "Add Service Reference" or "Add Web Reference".
3. **The client calls the proxy method.** The proxy turns the call into a SOAP XML message.
4. **The message goes over HTTP POST** to the service URL. SOAP 1.1 uses the `SOAPAction` header to name the operation.
5. **The service reads the XML,** runs the method and returns a SOAP response. If something fails, it returns a **SOAP Fault**, which is the error part of a SOAP message.
6. **The proxy turns the response back** into a .NET object, or throws an exception for a fault.

```mermaid
sequenceDiagram
    participant C as .NET client
    participant P as Generated proxy
    participant S as ASMX or SOAP service
    C->>S: GET Service.asmx?wsdl (at design time)
    S-->>C: WSDL describes operations and types
    C->>P: GetPolicy("P-1001")
    P->>S: HTTP POST, SOAP envelope in XML
    S-->>P: SOAP response, or a SOAP Fault
    P-->>C: Policy object, or an exception
```

**Parts of a SOAP message:**

- **Envelope:** the outer XML element. It says "this is a SOAP message".
- **Header:** optional. It holds extra data like security tokens or a transaction ID.
- **Body:** the actual call or the actual answer.
- **Fault:** inside the Body, only when there is an error.

**Parts of a WSDL 1.1 file:**

| Part | What it describes |
| --- | --- |
| `types` | The data types, as XML Schema (XSD) |
| `message` | The input and output messages |
| `portType` | The operations, like an interface |
| `binding` | How the operations travel: SOAP 1.1 or 1.2, document or RPC style |
| `service` | The URL where the service lives |

**SOAP 1.1 vs 1.2:** SOAP 1.1 uses content type `text/xml` and a separate `SOAPAction` header. SOAP 1.2 uses `application/soap+xml` and puts the action inside the content type. The envelope namespaces are also different.

**UDDI today:** the big public UDDI registries were shut down around 2006. Companies now share WSDL URLs directly, or use an API gateway like Azure API Management. Know what UDDI is, but say it is rarely used.

## Code you would write at work

An ASMX service (ASP.NET on .NET Framework 4.x):

```csharp
// PolicyService.asmx.cs
[WebService(Namespace = "http://contoso.com/insurance/")] // unique namespace, not tempuri.org
[WebServiceBinding(ConformsTo = WsiProfiles.BasicProfile1_1)]
public class PolicyService : System.Web.Services.WebService
{
    [WebMethod(Description = "Gets one policy by its number.")]
    public Policy GetPolicy(string policyNumber)
    {
        var policy = PolicyRepository.Find(policyNumber);
        if (policy == null)
            throw new SoapException("Policy not found.", SoapException.ClientFaultCode); // goes back as a Fault
        return policy;
    }
}

// XmlSerializer needs public properties and a public parameterless constructor
public class Policy
{
    public string Number { get; set; }
    public decimal Premium { get; set; }
}
```

A SOAP 1.1 request on the wire. You see this in Fiddler or in logs:

```xml
POST /PolicyService.asmx HTTP/1.1
Content-Type: text/xml; charset=utf-8
SOAPAction: "http://contoso.com/insurance/GetPolicy"

<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <GetPolicy xmlns="http://contoso.com/insurance/">
      <policyNumber>P-1001</policyNumber>
    </GetPolicy>
  </soap:Body>
</soap:Envelope>
```

Calling a SOAP service from modern .NET. Generate the proxy with "Connected Services > WCF Web Service Reference" in Visual Studio, or the `dotnet-svcutil` tool:

```csharp
// .NET 6 and later, with the generated proxy and the System.ServiceModel.Http package
var client = new PolicyServiceSoapClient(
    PolicyServiceSoapClient.EndpointConfiguration.PolicyServiceSoap);
try
{
    var policy = await client.GetPolicyAsync("P-1001");
    Console.WriteLine(policy.Premium);
    await client.CloseAsync();
}
catch (FaultException ex) // a SOAP Fault from the service
{
    Console.WriteLine("Service said: " + ex.Message);
    client.Abort(); // a faulted channel cannot be closed normally
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 2.0 | ASMX services with `[WebMethod]`. Clients use "Add Web Reference", which runs `wsdl.exe`. WSE add-on for WS-Security. | "ASMX was the first way to build SOAP services in .NET." |
| .NET Framework 3.0 to 3.5 | WCF arrives and replaces ASMX for new work. ASP.NET AJAX adds `[ScriptService]`, so JavaScript can call ASMX with JSON. | "From 3.0, Microsoft said to use WCF for new services." |
| .NET Framework 4.x | ASMX still works and is supported with the Framework, but Microsoft calls it a legacy technology. "Add Service Reference" makes WCF proxies. | "We kept old ASMX services running, but built new ones in Web API 2 or WCF." |
| .NET Core 1.0 to .NET 10 and later | No ASMX and no WCF server in the box. SOAP clients work through the `System.ServiceModel.*` packages and `dotnet-svcutil`. For a SOAP server, use the open-source **CoreWCF** project. | "On modern .NET we call SOAP services with svcutil proxies. New services are REST or gRPC." |

## Interview questions

### Q1. What is a web service? How is it different from a website?

**Say this first:** A website returns HTML for people to read in a browser. A web service returns data, like XML or JSON, for other programs to use. Web services let systems on different platforms talk to each other over HTTP.

<details>
<summary>Deeper answer</summary>

A web service has a defined contract: which operations exist, what inputs they take and what they return. For SOAP services, the WSDL is that contract. For REST APIs, the contract is often an OpenAPI (Swagger) file. Because the format is standard, a Java client can call a .NET service and the other way round.

</details>

**Follow-ups:**
- What is the difference between SOAP and REST?
- What is interoperability?

**Avoid saying:** "A web service is any website on the internet."

### Q2. What is SOAP? What are the parts of a SOAP message?

**Say this first:** SOAP is an XML-based message format for calling services. Every message has an Envelope, an optional Header and a Body. When there is an error, the Body holds a Fault element instead of the normal result.

<details>
<summary>Deeper answer</summary>

SOAP used to mean Simple Object Access Protocol. From SOAP 1.2, the name is no longer an acronym. SOAP usually travels over HTTP POST, but it can also use other transports, like TCP or message queues.

The Header carries data that is not the business data. Examples are security tokens, as in WS-Security, a message ID, or a transaction context. This is why SOAP is strong for enterprise needs. The WS-* standards add security, reliable delivery and transactions on top of it.

</details>

**Follow-ups:**
- What does a SOAP Fault contain? (in 1.1, `faultcode`, `faultstring` and `detail`)
- What is the difference between SOAP 1.1 and 1.2?

**Avoid saying:** "SOAP works only over HTTP."

### Q3. What is WSDL, and what does it contain?

**Say this first:** WSDL is an XML file that describes a SOAP service. It lists the operations, the message types, how messages are sent, and the service URL. Tools read it to generate client proxy classes. For ASMX, you get it by adding `?wsdl` to the URL.

<details>
<summary>Deeper answer</summary>

WSDL 1.1 has five main parts: `types`, `message`, `portType`, `binding` and `service`. The `portType` is like a C# interface. The `binding` says SOAP 1.1 or 1.2, and document or RPC style. The `service` gives the address. WSDL 2.0 renamed `portType` to `interface` and `port` to `endpoint`, but most real services still use WSDL 1.1.

In a contract-first project, the partner sends you a WSDL. You generate the code from it, not the other way round.

</details>

**Follow-ups:**
- What is the difference between contract-first and code-first?
- What is XSD?

**Avoid saying:** "WSDL is the data the service sends back." It describes the service; it is not the response.

### Q4. What is UDDI? Is it still used?

**Say this first:** UDDI is a standard for a directory of web services. Companies could publish their services there, and others could search for them. The big public UDDI registries shut down around 2006, so today it is rarely used. Teams share WSDL URLs directly or use an API gateway.

<details>
<summary>Deeper answer</summary>

UDDI was described as three kinds of pages:

- **White pages:** company names and contacts.
- **Yellow pages:** services grouped by business type.
- **Green pages:** technical details, like the WSDL.

Some companies ran private UDDI servers inside their network. Modern teams use a developer portal, for example the one in Azure API Management, to list their APIs.

</details>

**Follow-ups:**
- How do teams discover internal APIs today?
- What does Azure API Management do?

**Avoid saying:** "Every SOAP service must be registered in UDDI." It was never required.

### Q5. How do you create an ASMX web service? What attributes does it use?

**Say this first:** Add an `.asmx` file. Its class derives from `System.Web.Services.WebService` and has the `[WebService]` attribute with a unique namespace. Each public method that clients may call gets `[WebMethod]`. ASP.NET then builds the WSDL and a test page for you.

<details>
<summary>Deeper answer</summary>

Useful options on `[WebMethod]`:

- `EnableSession = true`: the method can use ASP.NET Session. It is off by default.
- `CacheDuration = 60`: caches the result for 60 seconds.
- `MessageName = "..."`: gives an overloaded method its own name in the WSDL.
- `Description = "..."`: shows up in the WSDL and the help page.

`[ScriptService]` on the class lets JavaScript call the service with JSON, through ASP.NET AJAX. The JSON response is wrapped in a `d` property, like `{ "d": {...} }`.

</details>

**Follow-ups:**
- Can you overload web methods? (yes, with `MessageName`, and `ConformsTo = WsiProfiles.None`)
- Why is the test form only available on localhost? (remote HTTP GET and POST are off by default for security)

**Avoid saying:** "Every public method of the class becomes a web method." Only methods with `[WebMethod]` do.

### Q6. Can you overload methods in an ASMX web service?

**Say this first:** Yes, but each overload needs its own `MessageName` in `[WebMethod]`. SOAP and WSDL need unique operation names. You also set `ConformsTo = WsiProfiles.None`, because the WS-I Basic Profile does not allow overloads.

<details>
<summary>Deeper answer</summary>

```csharp
[WebServiceBinding(ConformsTo = WsiProfiles.None)]
public class RateService : WebService
{
    [WebMethod(MessageName = "GetRateByCode")]
    public decimal GetRate(string code) { return RateStore.Get(code); }

    [WebMethod(MessageName = "GetRateByCodeAndDate")]
    public decimal GetRate(string code, DateTime date) { return RateStore.Get(code, date); }
}
```

The client sees two operations, `GetRateByCode` and `GetRateByCodeAndDate`. In practice, two clear method names are better than overloads.

</details>

**Follow-ups:**
- What is the WS-I Basic Profile?
- Can you overload operations in WCF? (yes, with `[OperationContract(Name = "...")]`)

**Avoid saying:** "Overloading is not possible in web services at all."

### Q7. What is the difference between ASMX and WCF?

**Say this first:** ASMX supports only SOAP over HTTP, hosted in IIS, with `XmlSerializer`. WCF supports many transports and bindings, like HTTP, TCP, named pipes and MSMQ. WCF can be hosted in IIS, a Windows service or a console app. It also has built-in security, reliable messaging and transactions.

<details>
<summary>Deeper answer</summary>

| | ASMX | WCF |
| --- | --- | --- |
| Transports | HTTP only | HTTP, TCP, named pipes, MSMQ |
| Hosting | IIS only | IIS, WAS, Windows service, self-host |
| Serializer | `XmlSerializer` | `DataContractSerializer` by default; `XmlSerializer` optional |
| Security | IIS, or the old WSE add-on | Message and transport security built in |
| Status | Legacy | Legacy on the server side; CoreWCF for modern .NET |

</details>

**Follow-ups:**
- What are the ABCs of WCF?
- Can a WCF service behave like an ASMX service? (yes, with `BasicHttpBinding`)

**Avoid saying:** "WCF is only for SOAP." WCF also supports REST-style HTTP with `WebHttpBinding`.

### Q8. What is the difference between SOAP and REST?

**Say this first:** SOAP is a protocol with a strict XML envelope and a WSDL contract. REST is an architectural style that uses HTTP verbs, URLs and status codes, usually with JSON. SOAP has built-in standards for security and transactions. REST is lighter, faster to build and easier for browsers and mobile apps.

<details>
<summary>Deeper answer</summary>

| | SOAP | REST |
| --- | --- | --- |
| Format | XML only | Usually JSON; can be XML |
| Contract | WSDL, strict | OpenAPI, optional |
| HTTP use | Mostly POST to one URL | GET, POST, PUT, DELETE on resource URLs |
| Errors | SOAP Fault | HTTP status codes plus a body, often Problem Details |
| Caching | Hard | Easy with GET and HTTP caching |
| Good fit | Banks, insurance, old enterprise partners | Web, mobile, Angular apps, microservices |

</details>

**Follow-ups:**
- Why would a bank still use SOAP?
- How do you call a SOAP service from Angular? (call your own .NET API, which calls the SOAP service)

**Avoid saying:** "REST is always more secure than SOAP." Security depends on how you build each one.

## Mistakes in real projects

1. **Leaving the namespace as `http://tempuri.org/`.** Two services can clash in clients. Fix: use your company's own URI in `[WebService(Namespace = ...)]`.
2. **Throwing plain exceptions.** Clients get a vague fault and server details may leak. Fix: throw `SoapException` (ASMX) or `FaultException` (WCF) with a safe message, and log the rest.
3. **Changing a method's name or parameter types.** Every client's proxy breaks. Fix: treat the WSDL as a contract; add new methods instead of changing old ones.
4. **Calling SOAP services from Angular directly.** You fight with XML, CORS and secrets in the browser. Fix: call your own .NET API, which calls the SOAP service.
5. **Timeouts and message size errors on big responses.** Fix: page the data, and raise limits like `maxReceivedMessageSize` on the client binding only as much as needed.

## Compare with

| | ASMX web service | WCF service | Web API 2 |
| --- | --- | --- | --- |
| Style | SOAP | SOAP, plus REST with `WebHttpBinding` | REST over HTTP |
| Format | XML | XML, binary on TCP, JSON | JSON or XML by content negotiation |
| Hosting | IIS | IIS, WAS, Windows service, self-host | IIS or OWIN self-host |
| Contract | WSDL, generated | WSDL from service contracts | Optional, Swagger with Swashbuckle |
| Use today | Maintain only | Maintain; CoreWCF if needed | Maintain; move to ASP.NET Core |

## Where I used this

- Did your project call any SOAP services, like a bank, insurer or government system? How did you make the proxy?
- Did you maintain any `.asmx` services? What did they do, and who called them?
- Did you ever debug a SOAP Fault or a timeout? Which tool did you use, like Fiddler or SoapUI?
- Did you replace a SOAP service with a REST API? How did you keep old clients working?

## Remember this

- SOAP = XML envelope with Header, Body and Fault. Usually HTTP POST.
- WSDL = the service's contract: types, message, portType, binding, service.
- UDDI = old service directory; public registries closed around 2006.
- ASMX: `WebService` class, `[WebMethod]`, `?wsdl`. Legacy, IIS only, HTTP only.
- Modern .NET calls SOAP with svcutil proxies; new services use REST or gRPC.
