# Content negotiation and media type formatters

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your Web API 2 returns orders. The Angular app wants JSON. An old billing system wants XML. The finance team wants a CSV file they can open in Excel. You do not want three copies of every action.

Then a tester opens `/api/orders` in Chrome and sees XML, not JSON. Everyone asks why. **Content negotiation** explains both: how one action can return many formats, and why the browser got XML.

## The idea in plain words

Think of a dosa stall. You order one masala dosa, and the cook makes the same dosa. Then the counter asks, "Plate, parcel in paper, or in a box?" If you say "parcel", they pack it in paper. If you say nothing, they use the usual plate.

- The dosa is your data, like a `List<OrderDto>`.
- Your "parcel, please" is the **`Accept` header** in the request.
- The person who packs it is a **media type formatter**.
- The usual plate is the **first formatter in the list**, which is JSON in Web API 2.

**Content negotiation** (often called **conneg**) is how the server picks the response format from what the client asks for. A **media type** is a format name like `application/json`, `application/xml` or `text/csv`. A **media type formatter** is a Web API class that turns objects into one media type, and reads that media type back into objects.

## How it works

**For the response (writing):**

1. The action returns data, for example `Ok(orders)`.
2. Web API asks the **content negotiator** (`IContentNegotiator`, by default `DefaultContentNegotiator`) to pick a formatter.
3. The negotiator checks the formatters in `config.Formatters` in this order of priority:
   - A **media type mapping** matches, for example `?format=csv` mapped to `text/csv`.
   - The **`Accept` header** matches. Values with a higher quality factor, like `q=1.0`, win over lower ones, like `q=0.9`.
   - The request's own **`Content-Type`** matches.
   - Otherwise, the **first formatter that can write the type**. This is usually JSON.
4. The chosen formatter writes the body and sets the `Content-Type` header of the response.

**For the request (reading):**

1. The client sends a body with a `Content-Type` header, like `application/json`.
2. Web API finds a formatter that can read that media type into the parameter type.
3. If none can, binding fails. The error says "No MediaTypeFormatter is available to read an object of type ...".

Web API 2 has these formatters by default, in this order:

1. `JsonMediaTypeFormatter`: JSON, using **Json.NET** (Newtonsoft.Json).
2. `XmlMediaTypeFormatter`: XML, using `DataContractSerializer` by default.
3. `FormUrlEncodedMediaTypeFormatter` and `JQueryMvcFormUrlEncodedFormatter`: HTML form posts, for reading only.

```mermaid
flowchart TD
    A[Action returns orders] --> N[Content negotiator]
    N --> M{Media type mapping? e.g. format=csv}
    M -->|yes| F1[CSV formatter]
    M -->|no| H{Accept header matches a formatter?}
    H -->|application/xml| F2[XML formatter]
    H -->|application/json| F3[JSON formatter]
    H -->|no match| D[First formatter that can write the type: JSON]
```

**Why Chrome shows XML.** Chrome sends an `Accept` header like `text/html,application/xhtml+xml,application/xml;q=0.9,...`. No formatter supports `text/html`. The XML formatter supports `application/xml`. So Web API picks XML. Angular's `HttpClient` sends `Accept: application/json, text/plain, */*` by default, so Angular gets JSON.

## Code you would write at work

JSON settings that most teams use, in `WebApiConfig.Register` (Web API 2, .NET Framework 4.x):

```csharp
var json = config.Formatters.JsonFormatter;
// camelCase names, so Angular gets orderId, not OrderId
json.SerializerSettings.ContractResolver = new CamelCasePropertyNamesContractResolver();
// EF navigation properties can point back to the parent; do not loop forever
json.SerializerSettings.ReferenceLoopHandling = ReferenceLoopHandling.Ignore;
json.SerializerSettings.DateTimeZoneHandling = DateTimeZoneHandling.Utc;

// JSON-only API: remove XML, so browsers also get JSON
config.Formatters.Remove(config.Formatters.XmlFormatter);
```

Let the client choose with a query string, like `?format=json`:

```csharp
config.Formatters.JsonFormatter.MediaTypeMappings.Add(
    new QueryStringMapping("format", "json", "application/json"));
```

A CSV formatter for an export endpoint:

```csharp
public class OrderCsvFormatter : BufferedMediaTypeFormatter
{
    public OrderCsvFormatter()
    {
        SupportedMediaTypes.Add(new MediaTypeHeaderValue("text/csv"));
        MediaTypeMappings.Add(new QueryStringMapping("format", "csv", "text/csv"));
    }

    public override bool CanReadType(Type type) => false; // export only, never reads input

    public override bool CanWriteType(Type type) =>
        typeof(IEnumerable<OrderDto>).IsAssignableFrom(type);

    public override void WriteToStream(Type type, object value, Stream stream, HttpContent content)
    {
        using (var writer = new StreamWriter(stream))
        {
            writer.WriteLine("Id,Customer,Total");
            foreach (var o in (IEnumerable<OrderDto>)value)
                // Quotes keep commas inside names safe; invariant culture keeps "." as decimal point
                writer.WriteLine($"{o.Id},\"{o.Customer.Replace("\"", "\"\"")}\",{o.Total.ToString(CultureInfo.InvariantCulture)}");
        }
    }
}
// WebApiConfig: config.Formatters.Add(new OrderCsvFormatter());
```

Now one action serves all three formats:

```csharp
[HttpGet, Route("api/orders")]
public IHttpActionResult List() => Ok(_orders.GetRecent(100));
// Accept: application/json  -> JSON
// Accept: application/xml   -> XML (if the XML formatter is kept)
// /api/orders?format=csv    -> CSV
```

Return 406 Not Acceptable instead of falling back to JSON:

```csharp
config.Services.Replace(typeof(IContentNegotiator),
    new DefaultContentNegotiator(excludeMatchOnTypeOnly: true));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ASP.NET MVC 1 to 5 | No content negotiation. `Json(...)` returns `JsonResult`, which uses `JavaScriptSerializer`. It keeps PascalCase names and writes dates like `"\/Date(1700000000000)\/"`. | "MVC 5 JsonResult is fixed JSON with old date format. Web API has real content negotiation." |
| ASP.NET Web API 1 and 2 | Media type formatters in `config.Formatters`. JSON with Json.NET, XML with `DataContractSerializer`. Default fallback to the first formatter that can write the type. | "In Web API 2 we set camelCase on the JSON formatter and removed the XML formatter." |
| ASP.NET Core 1.0 to 2.2 | **Input and output formatters** in `MvcOptions`. JSON with Json.NET. XML must be added. | "Core split formatters into input and output formatters." |
| ASP.NET Core 3.0 to 10 and later | **System.Text.Json** is the default, with camelCase names. `AddNewtonsoftJson()` brings back Json.NET. `AddXmlSerializerFormatters()` adds XML. `RespectBrowserAcceptHeader` and `ReturnHttpNotAcceptable` are `false` by default. `[Produces]` and `[Consumes]` attributes limit formats. | "In Core, JSON is System.Text.Json and camelCase by default. Browsers get JSON, because Core ignores the browser Accept header unless you turn it on." |

## Interview questions

### Q1. What is content negotiation in Web API?

**Say this first:** Content negotiation is how Web API picks the response format. The client says what it wants in the `Accept` header, like `application/json` or `application/xml`. Web API finds a media type formatter that supports it and uses it to write the body. One action can serve JSON, XML or any custom format.

<details>
<summary>Deeper answer</summary>

The default negotiator checks four things in order. First, media type mappings, like a query string value. Then the `Accept` header, with quality factors. Then the request's `Content-Type`. Last, the first formatter that can write the type. The chosen formatter also sets the response `Content-Type` header. HTTP also has `Accept-Language` and `Accept-Encoding`. But in Web API, "content negotiation" usually means picking the media type.

</details>

**Follow-ups:**
- What is a quality factor, like `q=0.9`?
- What happens if no formatter matches the `Accept` header?

**Avoid saying:** "The server decides the format from the URL extension." That is only one optional mapping.

### Q2. Why does my Web API return XML in Chrome but JSON in Postman or Angular?

**Say this first:** Chrome sends an `Accept` header that includes `application/xml`, so the XML formatter matches. Postman and Angular send `application/json` or `*/*`, so JSON wins. For a JSON-only API, I remove the XML formatter in `WebApiConfig`.

<details>
<summary>Deeper answer</summary>

Two fixes are common:

- `config.Formatters.Remove(config.Formatters.XmlFormatter);` This is the clean fix for a JSON-only API.
- Add `text/html` to the JSON formatter's `SupportedMediaTypes`. This works, but the response then says `Content-Type: text/html`, which is not true.

ASP.NET Core avoids this by default. It ignores browser `Accept` headers that contain `*/*`, unless `RespectBrowserAcceptHeader` is `true`.

</details>

**Follow-ups:**
- What does Angular's `HttpClient` send in the `Accept` header?
- Is it bad to keep the XML formatter? (only if no client needs XML; it adds surface to test)

**Avoid saying:** "Chrome cannot show JSON." It can; it just asked for XML.

### Q3. What is a media type formatter, and how do you write a custom one?

**Say this first:** A media type formatter turns objects into one format and reads that format back. To write one, inherit `BufferedMediaTypeFormatter` for sync code or `MediaTypeFormatter` for async code. Add the media types it supports, override `CanReadType`, `CanWriteType` and the write method, then add it to `config.Formatters`.

<details>
<summary>Deeper answer</summary>

A CSV export is the usual example. The formatter supports `text/csv`, says it can write `IEnumerable<OrderDto>`, and writes lines to the stream. With a `QueryStringMapping`, `/api/orders?format=csv` picks it. Other real examples are a vCard formatter, a PDF formatter, or a Protocol Buffers formatter for fast service-to-service calls. Keep formatters thin. Put business logic in services, not in the formatter.

</details>

**Follow-ups:**
- What is the difference between `BufferedMediaTypeFormatter` and `MediaTypeFormatter`?
- How would you return Excel files? (a custom formatter, or an action that returns a file)

**Avoid saying:** "We added an `if` in every action to return CSV." That repeats code; a formatter does it once.

### Q4. How do you return camelCase JSON from Web API 2?

**Say this first:** Set the JSON formatter's `ContractResolver` to `CamelCasePropertyNamesContractResolver` in `WebApiConfig`. Then `OrderId` in C# becomes `orderId` in JSON, which matches TypeScript naming in Angular.

<details>
<summary>Deeper answer</summary>

Other Json.NET settings people often set on `config.Formatters.JsonFormatter.SerializerSettings`:

- `ReferenceLoopHandling.Ignore`, to stop errors from EF entities that point back to each other. A better fix is to return DTOs.
- `NullValueHandling.Ignore`, to skip null properties.
- `DateTimeZoneHandling.Utc`, so all dates go out in UTC.
- `Converters.Add(new StringEnumConverter())`, to send enums as names.

Web API 2 writes dates in ISO 8601 format by default, like `2026-12-22T10:30:00Z`. In ASP.NET Core 3.0 and later, camelCase is already the default.

</details>

**Follow-ups:**
- What is the "self-referencing loop detected" error?
- How do you send enums as strings?

**Avoid saying:** "Rename the C# properties to camelCase." That breaks C# naming rules.

### Q5. What happens when the client asks for a format the server cannot produce?

**Say this first:** By default, Web API 2 does not return an error. It falls back to the first formatter that can write the type, usually JSON. To return **406 Not Acceptable** instead, replace the negotiator with `new DefaultContentNegotiator(excludeMatchOnTypeOnly: true)`.

<details>
<summary>Deeper answer</summary>

The fallback is friendly but can hide client bugs. A strict API returns 406, so the client knows its request was wrong. In ASP.NET Core, the same switch is `options.ReturnHttpNotAcceptable = true`. On the request side, a body with an unsupported `Content-Type` cannot be read. Core returns **415 Unsupported Media Type** for that, especially with `[ApiController]` or `[Consumes]`.

</details>

**Follow-ups:**
- What is the difference between 406 and 415?
- How does `[Produces("application/json")]` work in Core?

**Avoid saying:** "It returns 404." Nothing is missing; the format is the problem.

### Q6. Why is my `[FromBody]` parameter null in a POST?

**Say this first:** Usually the `Content-Type` header is wrong or missing, so no formatter reads the body. Or the JSON does not match the class, for example a wrong property type. I check the request headers first, then the JSON shape, then `ModelState` errors.

<details>
<summary>Deeper answer</summary>

Common causes:

- jQuery's default `Content-Type` is form-urlencoded, but the code sends a JSON string.
- The JSON has a number as a string where the class has `int`, or a date in a bad format.
- The DTO has no public setters, or no parameterless constructor.
- The body is read twice, for example by a filter, so it is empty for binding.

Json.NET is forgiving with property name case, so case is rarely the problem. Errors from the formatter are added to `ModelState`, so `if (!ModelState.IsValid) return BadRequest(ModelState);` shows them.

</details>

**Follow-ups:**
- How do you see the raw request? (Fiddler, browser dev tools, or logging in a message handler)
- Why can the body be read only once?

**Avoid saying:** "Web API cannot bind JSON." It can, when `Content-Type` is `application/json`.

### Q7. How is this different in ASP.NET Core?

**Say this first:** Core has input formatters and output formatters, configured on `AddControllers`. JSON uses System.Text.Json by default since Core 3.0, with camelCase names. XML is off until you call `AddXmlSerializerFormatters()`. Core also ignores browser `Accept` headers by default, so browsers get JSON.

<details>
<summary>Deeper answer</summary>

```csharp
builder.Services.AddControllers(options =>
{
    options.ReturnHttpNotAcceptable = true;  // 406 for formats we do not support
})
.AddXmlSerializerFormatters();               // only if a client needs XML
```

Use `[Produces("application/json")]` to fix the output format of an action, and `[Consumes("application/json")]` to limit input. When moving from Web API 2, watch for Json.NET features that System.Text.Json handles differently, like reference loops, converters and some date formats. `AddNewtonsoftJson()` keeps Json.NET while you move.

</details>

**Follow-ups:**
- Why might you keep Newtonsoft.Json in a Core app?
- How do you handle reference loops in System.Text.Json? (`ReferenceHandler.IgnoreCycles`, .NET 6 and later)

**Avoid saying:** "Core always uses Newtonsoft.Json." It moved to System.Text.Json in 3.0.

## Mistakes in real projects

1. **Returning EF entities.** Navigation properties cause loops and huge responses. Fix: return DTOs, and use `ReferenceLoopHandling.Ignore` only as a safety net.
2. **Hacking `text/html` into the JSON formatter.** The `Content-Type` header lies, and some tools break. Fix: remove the XML formatter instead.
3. **Culture bugs in custom formatters.** A server with a different culture writes `1,5` instead of `1.5` in CSV. Fix: use `CultureInfo.InvariantCulture`.
4. **Changing JSON settings without telling clients.** Turning on camelCase breaks the old Angular code that reads `OrderId`. Fix: agree the contract and version the API.
5. **Business logic inside a formatter.** Filtering or security checks hide in the format layer. Fix: keep formatters about format only.

## Compare with

| | Web API 2 content negotiation | MVC 5 `JsonResult` | ASP.NET Core formatters |
| --- | --- | --- | --- |
| Who picks the format | Client, through `Accept` | Fixed: always JSON | Client, but browser `Accept` ignored by default |
| JSON library | Json.NET | `JavaScriptSerializer` | System.Text.Json (Json.NET optional) |
| Default names | As in C# (PascalCase) | As in C# (PascalCase) | camelCase |
| Dates | ISO 8601 | `"\/Date(...)\/"` | ISO 8601 |
| XML | On by default | No | Off until added |

## Where I used this

- Did your API return only JSON, or also XML or CSV? Who needed the other formats?
- Did you change JSON settings like camelCase, dates or enums? Did any client break?
- Did you ever debug a null `[FromBody]` parameter? What was wrong?
- Did you build an export feature? Was it a formatter or a file download action?

## Remember this

- Content negotiation picks the formatter from mappings, then `Accept`, then `Content-Type`, then the first that can write the type.
- Web API 2 default formatters: JSON (Json.NET) first, then XML, then form-urlencoded.
- Chrome gets XML because its `Accept` header includes `application/xml`. Remove the XML formatter for JSON-only APIs.
- No match means fallback to JSON. Use `excludeMatchOnTypeOnly: true` for 406.
- Core: System.Text.Json, camelCase, XML off, browser `Accept` ignored by default.
