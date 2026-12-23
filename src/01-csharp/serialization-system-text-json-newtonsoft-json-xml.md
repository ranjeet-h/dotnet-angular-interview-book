# Serialization: System.Text.Json, Newtonsoft.Json, XML

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your Angular app calls an API to get an order. The order is a C# object in the server's memory. The browser cannot read C# objects. They must travel over the network as text, usually JSON, and become a TypeScript object on the other side.

The team moves an old Web API 2 project to ASP.NET Core. Suddenly some Angular screens show empty fields, enums arrive as numbers, and one endpoint fails with "A possible object cycle was detected". The C# classes did not change. The JSON library did. Knowing how serializers differ saves days of debugging.

## The idea in plain words

Think of sending a cupboard to another city by train. You cannot send it in one piece. So you take it apart, pack the parts in a box with a list, and send the box. At the other end, someone opens the box and puts the cupboard together again from the list.

- Taking it apart and packing it is **serialization**.
- Putting it together at the other end is **deserialization**.
- The packing list format is JSON or XML.
- If the two sides read the list differently, for example "Shelf" vs "shelf", parts go missing.

**Serialization** is turning an object into a format that can be stored or sent, like JSON text, XML text or bytes. **Deserialization** is turning that format back into an object.

## How it works

1. You call the serializer, for example `JsonSerializer.Serialize(order)`.
2. The serializer finds the public properties of the type. Older libraries do this with reflection. Newer ones can also use code made at build time by a **source generator**.
3. It writes each property as a name and a value, for example `"total": 1250.5`.
4. Rules decide the details. Examples: camelCase or PascalCase names, enums as numbers or strings, dates in ISO 8601 format, and what to do with null values.
5. To deserialize, it reads the text, creates the object, and sets each property whose name matches.
6. In a web API, the framework does steps 1 to 5 for you. It reads the request body into your parameter, a step called **model binding**. It writes your return value as the response.

In .NET there are three common choices:

| Library | Namespace | Where you meet it |
| --- | --- | --- |
| Newtonsoft.Json (Json.NET) | `Newtonsoft.Json` | Web API 2, ASP.NET Core 1 and 2, lots of older code |
| System.Text.Json | `System.Text.Json` | Built in from .NET Core 3.0. The default in ASP.NET Core 3.0 and later |
| XML serializers | `System.Xml.Serialization`, `System.Runtime.Serialization` | SOAP, WCF, bank and government integrations, old config files |

```mermaid
flowchart LR
    O[C# Order object] -->|Serialize| J["{ id: 7, total: 1250.5 }"]
    J -->|HTTP| A[Angular app]
    A -->|POST body| J2[JSON text]
    J2 -->|Deserialize, model binding| O2[C# Order parameter]
```

## Code you would write at work

Web API 2 on .NET Framework 4.6.1 uses Newtonsoft.Json. Typical setup for an Angular client:

```csharp
// App_Start/WebApiConfig.cs (ASP.NET Web API 2)
var json = config.Formatters.JsonFormatter;
json.SerializerSettings.ContractResolver = new CamelCasePropertyNamesContractResolver(); // Angular expects camelCase
json.SerializerSettings.ReferenceLoopHandling = ReferenceLoopHandling.Ignore;           // stop EF navigation loops
json.SerializerSettings.Converters.Add(new StringEnumConverter());                      // "Shipped", not 2
config.Formatters.Remove(config.Formatters.XmlFormatter);                               // JSON only
```

The same choices in ASP.NET Core 6 and later, with System.Text.Json. camelCase is already the default here:

```csharp
// Program.cs
builder.Services.AddControllers().AddJsonOptions(o =>
{
    o.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter());     // enums as strings
    o.JsonSerializerOptions.ReferenceHandler = ReferenceHandler.IgnoreCycles;  // .NET 6+: skip cycles
});
```

Serializing by hand, and the attributes you use most:

```csharp
public class OrderDto
{
    [JsonPropertyName("orderNo")] public int Id { get; set; }   // Newtonsoft: [JsonProperty("orderNo")]
    public decimal Total { get; set; }
    [JsonIgnore] public string InternalNote { get; set; }        // never sent to the client
}

var options = new JsonSerializerOptions(JsonSerializerDefaults.Web); // camelCase + case-insensitive, like ASP.NET Core
string text = JsonSerializer.Serialize(new OrderDto { Id = 7, Total = 1250.5m }, options);
// {"orderNo":7,"total":1250.5}
OrderDto back = JsonSerializer.Deserialize<OrderDto>(text, options);
```

A custom converter, for a partner API that sends dates as "25-12-2026":

```csharp
public sealed class DayMonthYearConverter : JsonConverter<DateTime>
{
    private const string Format = "dd-MM-yyyy";

    public override DateTime Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options) =>
        DateTime.ParseExact(reader.GetString()!, Format, CultureInfo.InvariantCulture); // fixed culture, not the server's

    public override void Write(Utf8JsonWriter writer, DateTime value, JsonSerializerOptions options) =>
        writer.WriteStringValue(value.ToString(Format, CultureInfo.InvariantCulture));
}
```

XML with `XmlSerializer`, for an old SOAP-style partner. This works on .NET Framework and .NET:

```csharp
[XmlRoot("Invoice")]
public class InvoiceXml                       // needs a public parameterless constructor
{
    [XmlAttribute("no")] public string Number { get; set; }
    [XmlElement("Amount")] public decimal Amount { get; set; }
}

var serializer = new XmlSerializer(typeof(InvoiceXml));   // cache this; creating it is costly
using (var writer = new StringWriter())   // this form also works in C# 7.3
{
    serializer.Serialize(writer, new InvoiceXml { Number = "INV-1", Amount = 500 });
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: MVC 5 | `Controller.Json()` uses `JavaScriptSerializer`. Dates look like `"\/Date(1700000000000)\/"`. GET needs `JsonRequestBehavior.AllowGet`. | "Old MVC 5 JSON results used JavaScriptSerializer, so we often switched to Json.NET." |
| .NET Framework 4.x: Web API 2 | Newtonsoft.Json is the default JSON formatter. An XML formatter is also on by default. The client picks one with the `Accept` header. | "Web API 2 uses Json.NET. We set camelCase and removed the XML formatter." |
| .NET Framework 4.x: WCF | `DataContractSerializer` with `[DataContract]` and `[DataMember]`. | "WCF services use DataContractSerializer, which is opt-in per member." |
| ASP.NET Core 1.x and 2.x | Newtonsoft.Json is the default. | "Before 3.0, Core also used Json.NET." |
| ASP.NET Core 3.0 to 5 | System.Text.Json is the default. `AddNewtonsoftJson()` brings Json.NET back. .NET 5 adds `ReferenceHandler.Preserve`. | "From 3.0, Core uses System.Text.Json. We added AddNewtonsoftJson during migration where we needed it." |
| .NET 6 | `ReferenceHandler.IgnoreCycles`. Source generation with `JsonSerializerContext`. `JsonNode` for editing JSON without a class. | "Source generation makes System.Text.Json faster and AOT-friendly." |
| .NET 7 and 8 | .NET 7: polymorphism with `[JsonPolymorphic]` and `[JsonDerivedType]`, and `[JsonRequired]`. .NET 8: snake_case and kebab-case naming policies, and an option to reject unknown JSON properties. | "Most reasons to keep Json.NET are gone in .NET 8." |
| .NET 9 and later | `BinaryFormatter` is removed: it always throws. System.Text.Json keeps getting features. Check the docs for your version. | "We never use BinaryFormatter. It is insecure and removed." |

System.Text.Json also ships as a NuGet package for .NET Framework. Newer package versions dropped older Framework versions. Check the package page before adding it to a 4.6.1 project.

## Interview questions

### Q1. What is serialization, and where do you use it?

**Say this first:** Serialization turns an object into a format that can be stored or sent, like JSON or XML. Deserialization turns it back. I use it in every Web API: request bodies become C# objects, and return values become JSON for Angular.

<details>
<summary>Deeper answer</summary>

Other places: caching objects in Redis, sending messages to Azure Service Bus, saving settings to a file, and calling partner APIs. JSON is the normal choice for web APIs. XML still appears in SOAP services and bank or government integrations. Binary formats like Protobuf are used in gRPC for speed.

</details>

**Follow-ups:**
- Where does ASP.NET Core deserialize the request body? (input formatters during model binding)
- What is content negotiation? (The server picks JSON or XML from the request's `Accept` header.)

**Avoid saying:** "Serialization is converting to JSON." JSON is one format of many.

### Q2. What are the main differences between System.Text.Json and Newtonsoft.Json?

**Say this first:** System.Text.Json is built into .NET, faster, and uses less memory. It is also stricter by default. Newtonsoft.Json is older, more relaxed and has more features, so many old projects use it. In new ASP.NET Core projects, I use System.Text.Json.

<details>
<summary>Deeper answer</summary>

| Behaviour | System.Text.Json (plain defaults) | Newtonsoft.Json |
| --- | --- | --- |
| Property name match when reading | Case-sensitive | Case-insensitive |
| Output names | As written (PascalCase) | As written (PascalCase) |
| Numbers in quotes, like `"5"` | Error | Read as a number |
| Public fields | Ignored | Included |
| Reference loops | Error | Error (option to ignore) |
| HTML characters like `<` | Escaped as `\u003C` | Not escaped |

ASP.NET Core does not use the plain defaults. It uses `JsonSerializerDefaults.Web`. That means camelCase names, case-insensitive reading, and numbers in quotes allowed. So the big surprise comes when you call `JsonSerializer` by hand without options.

</details>

**Follow-ups:**
- Why would you keep Newtonsoft in a new project? (old converters, `JObject` code, special features)
- How do you switch ASP.NET Core back to Newtonsoft? (`AddNewtonsoftJson()` from the Microsoft.AspNetCore.Mvc.NewtonsoftJson package)

**Avoid saying:** "They are the same, just from different companies." The defaults differ, and that breaks clients.

### Q3. Why are some properties null after deserialization?

**Say this first:** Usually the names do not match. Plain System.Text.Json is case-sensitive, so `"orderId"` in JSON does not fill `OrderId`. Other reasons: the property has no public setter, or the value type does not match, like a number sent as a string.

<details>
<summary>Deeper answer</summary>

Fixes:

- Use `JsonSerializerDefaults.Web`, or set `PropertyNameCaseInsensitive = true`.
- Add `[JsonPropertyName("orderId")]` when the partner's name is different.
- For a number sent in quotes, set `NumberHandling = JsonNumberHandling.AllowReadingFromString`.

To catch these early, .NET 8 can reject JSON properties that the class does not have. Use `JsonUnmappedMemberHandling.Disallow`. Then a wrong name fails loudly instead of leaving a null.

</details>

**Follow-ups:**
- How do you make a property required? (`[JsonRequired]`, or the C# 11 `required` keyword in .NET 7+)
- Does System.Text.Json use constructors with parameters? (Yes, from .NET 5. The parameter names must match the property names.)

**Avoid saying:** "The API is broken." Check the name, the case and the type first.

### Q4. You get "A possible object cycle was detected". What is it and how do you fix it?

**Say this first:** The object has a loop. For example, an `Order` has a `Customer`, and that `Customer` has a list of `Orders`. The serializer would go round forever, so it stops with an error. The best fix is to return a DTO with only the fields the client needs.

<details>
<summary>Deeper answer</summary>

This often happens when an API returns EF entities with navigation properties. Fixes, best first:

1. **DTOs.** Return a small class. It has no loops, sends less data and does not expose the database shape.
2. **`ReferenceHandler.IgnoreCycles`** (.NET 6+). It writes null where the loop would start.
3. **`ReferenceHandler.Preserve`** (.NET 5+). It adds `$id` and `$ref` markers. The Angular side must understand them.
4. In Newtonsoft: `ReferenceLoopHandling.Ignore`.

</details>

**Follow-ups:**
- Why should an API not return EF entities directly? (loops, over-posting, leaking columns, lazy loading surprises)
- What is over-posting? (The client sends fields it should not change, and model binding sets them.)

**Avoid saying:** "Increase MaxDepth." The data has a loop; a deeper limit does not fix it.

### Q5. How do you send enums as strings instead of numbers?

**Say this first:** Add a string enum converter. In System.Text.Json it is `JsonStringEnumConverter`. In Newtonsoft it is `StringEnumConverter`. You can add it globally in the options, or on one property or enum with an attribute.

<details>
<summary>Deeper answer</summary>

Strings are safer for clients. If someone reorders the enum in C#, the numbers change, but the names do not. The Angular side can then use a string union type like `'Pending' | 'Shipped'`. For Native AOT in .NET 8 and later, use the generic `JsonStringEnumConverter<TEnum>`.

</details>

**Follow-ups:**
- What happens when the client sends an enum name that does not exist? (Deserialization fails with a `JsonException`, and ASP.NET Core returns 400.)

**Avoid saying:** "Enums can only be numbers in JSON."

### Q6. When do you write a custom JsonConverter?

**Say this first:** When the JSON format does not match my C# type and an attribute cannot fix it. A common case is a partner that sends dates as "dd-MM-yyyy", or money as a string. I inherit `JsonConverter<T>` and write the `Read` and `Write` methods.

<details>
<summary>Deeper answer</summary>

Register the converter in `JsonSerializerOptions.Converters` for all uses, or with `[JsonConverter(typeof(MyConverter))]` on one property. Always parse with `CultureInfo.InvariantCulture`. A server set to the India culture and a server set to the US culture read dates differently. In Newtonsoft, you inherit `JsonConverter<T>` from its own namespace and override `ReadJson` and `WriteJson`.

</details>

**Follow-ups:**
- What is `Utf8JsonReader`? (a fast, forward-only reader of JSON bytes)
- When would you use `JsonDocument` or `JsonNode` instead? (to read or edit JSON without a class)

**Avoid saying:** "Change the server's date format in Windows settings." That breaks other code.

### Q7. What is the difference between XmlSerializer and DataContractSerializer?

**Say this first:** `XmlSerializer` serializes all public read-write properties and lets you control the XML shape with attributes like `[XmlAttribute]`. `DataContractSerializer` is the one WCF uses. On a `[DataContract]` class it is opt-in: only members marked `[DataMember]` are included.

<details>
<summary>Deeper answer</summary>

| | XmlSerializer | DataContractSerializer |
| --- | --- | --- |
| What it includes | Public properties and fields, unless `[XmlIgnore]` | With `[DataContract]`: only `[DataMember]` members, even private ones. Without it: public members |
| Control of XML shape | Full: attributes vs elements, names | Little: mostly elements |
| Needs a public parameterless constructor | Yes | No |
| `Dictionary<K,V>` | Not supported | Supported |
| Typical use | Partner XML formats, SOAP via ASMX, config | WCF services |

Create an `XmlSerializer` once and reuse it. Some constructors generate a temporary assembly each time, which can leak memory.

</details>

**Follow-ups:**
- How do you return XML from ASP.NET Core? (`AddXmlSerializerFormatters()` and an `Accept: application/xml` header)

**Avoid saying:** "XML is dead." Many bank, tax and government systems in India still use it.

### Q8. Why are BinaryFormatter and Newtonsoft's TypeNameHandling dangerous?

**Say this first:** Both let the incoming data decide which .NET type to create. An attacker can send data that creates a dangerous type and runs code on the server. This is called an **insecure deserialization** attack. `BinaryFormatter` is removed in .NET 9. `TypeNameHandling` should stay `None` for data from outside.

<details>
<summary>Deeper answer</summary>

With `TypeNameHandling.All` or `Auto`, Json.NET reads a `$type` field from the JSON and creates that type. If the JSON comes from a user, they control `$type`. If you really need polymorphic types, use a known list. In .NET 7 and later, System.Text.Json does this with `[JsonPolymorphic]` and `[JsonDerivedType]`. In Json.NET, use a custom `SerializationBinder` that allows only your types.

</details>

**Follow-ups:**
- What would you use instead of `BinaryFormatter`? (System.Text.Json, or Protobuf or MessagePack for binary)
- Is this in the OWASP Top 10? (Yes, under software and data integrity failures.)

**Avoid saying:** "It is safe because our API needs a login." Logged-in users can still send bad data.

### Q9. How do you make System.Text.Json faster?

**Say this first:** Reuse one `JsonSerializerOptions` object. Creating new options on every call throws away the cache it builds. For more speed, and for Native AOT, use the source generator with a `JsonSerializerContext`.

<details>
<summary>Deeper answer</summary>

```csharp
[JsonSerializable(typeof(OrderDto))]
public partial class AppJsonContext : JsonSerializerContext { } // code is generated at build time

string json = JsonSerializer.Serialize(dto, AppJsonContext.Default.OrderDto); // no reflection at run time
```

Other tips: serialize straight to the response stream with `SerializeAsync`, and do not build a big string first. Return DTOs with only the fields you need.

</details>

**Follow-ups:**
- Why does source generation help Native AOT? (It removes the reflection that trimming can break.)

**Avoid saying:** "Switch to Newtonsoft for speed." System.Text.Json is usually faster.

## Mistakes in real projects

1. **New `JsonSerializerOptions` on every call.** Slow, and memory keeps growing. Fix: one static, reused options object.
2. **Returning EF entities from the API.** Object cycles, extra data and leaked columns. Fix: return DTOs.
3. **Migrating from Web API 2 to Core without checking JSON.** Field names, enums and dates change, and Angular breaks. Fix: compare old and new responses, and set options to match. Use `AddNewtonsoftJson` for a short time if needed.
4. **Parsing dates with the server's culture.** It works on a dev machine and fails on the Azure server. Fix: ISO 8601 dates, or `CultureInfo.InvariantCulture`.
5. **`TypeNameHandling.Auto` on public endpoints.** A remote code risk. Fix: keep it `None`, or use a known type list.

## Compare with

| | System.Text.Json | Newtonsoft.Json | XmlSerializer |
| --- | --- | --- | --- |
| Format | JSON | JSON | XML |
| Comes with .NET | Yes, from .NET Core 3.0 | No, a NuGet package | Yes |
| Default in | ASP.NET Core 3.0 and later | Web API 2, ASP.NET Core 1 and 2 | Web API 2 XML formatter |
| Speed | Fast | Slower | Slower |
| Default reading rules | Strict | Relaxed | Strict about types |
| Rename attribute | `[JsonPropertyName]` | `[JsonProperty]` | `[XmlElement]`, `[XmlAttribute]` |
| Ignore attribute | `[JsonIgnore]` | `[JsonIgnore]`, from its own namespace | `[XmlIgnore]` |

## Where I used this

- Which JSON library does your Web API 2 project use, and what settings are in `WebApiConfig`?
- Did you ever see camelCase vs PascalCase problems between Angular and the API? How did you fix them?
- Did you integrate with a partner that used XML or odd date formats? What did you write?
- Did you hit an object cycle error from EF entities? Did you switch to DTOs?

## Remember this

- Serialize = object to text or bytes. Deserialize = back to an object.
- Web API 2 and Core 1 and 2 use Newtonsoft. Core 3.0 and later use System.Text.Json.
- Plain System.Text.Json is case-sensitive. ASP.NET Core's web defaults are camelCase and case-insensitive.
- Object cycle: return DTOs, or use `ReferenceHandler.IgnoreCycles`.
- Never use `BinaryFormatter` or `TypeNameHandling` with outside data.
