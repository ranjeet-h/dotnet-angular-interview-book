# .NET Core 1.0 to 3.1

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET Core was the new, cross-platform and open source rewrite that later became today's .NET.

## Release facts

| Version | Released | Type | End of support |
| --- | --- | --- | --- |
| 1.0 | June 2016 | LTS | June 27, 2019 |
| 2.0 | August 2017 | STS | October 1, 2018 |
| 2.1 | May 2018 | LTS | August 21, 2021 |
| 2.2 | December 2018 | STS | December 23, 2019 |
| 3.0 | September 2019 | STS | March 3, 2020 |
| 3.1 | December 2019 | LTS | December 13, 2022 |

All of these are out of support today.

## What changed that matters

- **1.0:** Runs on Windows, Linux and macOS. ASP.NET Core 1.0 and EF Core 1.0 ship with it.
- **2.0:** .NET Standard 2.0 brought many missing APIs. Razor Pages arrived.
- **2.1:** `Span<T>`, `IHttpClientFactory`, SignalR for ASP.NET Core, global tools.
- **2.2:** Health checks and faster in-process hosting on IIS.
- **3.0:** `System.Text.Json`, C# 8, gRPC, Worker Service, Blazor Server, Windows Forms and WPF on Windows.
- **3.1:** The long term release of the 3.x line.

The big ideas that stay today:

1. **Built-in dependency injection.**
2. **Middleware pipeline** instead of HTTP modules.
3. **Kestrel**, a fast cross-platform web server.
4. **Configuration from many sources**, not only `web.config`.

**.NET Standard** is a list of APIs that a library promises to use. Both Framework and Core apps can use a `netstandard2.0` library.

### Code that shows the new ideas

**Dependency injection** is part of the framework. In MVC 5 you added a library for it.

```csharp
// ASP.NET Core 3.1, Startup.cs
public void ConfigureServices(IServiceCollection services)
{
    services.AddControllers();
    services.AddScoped<IOrderService, OrderService>();
}
```

**`IHttpClientFactory`** (2.1) fixes two old problems with `HttpClient`. New clients per call used up sockets. One static client could miss DNS changes.

```csharp
services.AddHttpClient<PaymentClient>(c =>
{
    c.BaseAddress = new Uri(config["Payments:Url"]);
    c.Timeout = TimeSpan.FromSeconds(10);
});
```

**Configuration** comes from files, environment variables and secret stores. Later sources win.

```csharp
var timeout = configuration.GetValue<int>("Payments:TimeoutSeconds");
```

**`Span<T>`** (2.1) is a view over part of an array or string. It reads a slice without a copy.

```csharp
ReadOnlySpan<char> year = "2026-12-23".AsSpan(0, 4);
int value = int.Parse(year);   // no substring is created
```

### Upgrade points you may meet

- 2.x to 3.x was the biggest step. Routing moved to endpoint routing.
- `Newtonsoft.Json` is no longer the default from 3.0. Some JSON behaviour changes.
- ASP.NET Core 3.0 no longer runs on .NET Framework.
- EF Core 3.0 stopped running filters in memory without telling you.
- Synchronous reads and writes of the request body are blocked by default from 3.0.

## What interviewers ask

### Q1. Why did Microsoft create .NET Core?

**Say this first:** They wanted .NET to run on many operating systems, to be open source, and to be fast and modular. The old Framework was tied to Windows and IIS.

<details>
<summary>Deeper answer</summary>

Core apps can ship their own runtime. Two apps on one server can use different versions. Containers and Linux hosting became easy.

</details>

**Follow-ups:**
- What did you lose compared to the Framework?

### Q2. What did the Framework have that .NET Core did not?

**Say this first:** Web Forms, WCF server hosting and Windows Workflow were not carried over. Teams need other options for them.

<details>
<summary>Deeper answer</summary>

For WCF, teams use the community CoreWCF project, gRPC or Web API. For Web Forms, they rewrite in Razor Pages, Blazor or an Angular front end with an API.

</details>

### Q3. What is .NET Standard, and do you need it today?

**Say this first:** It is a contract that lets one library work on several .NET types. I use `netstandard2.0` only when a Framework app must share the code.

<details>
<summary>Deeper answer</summary>

For new code that only runs on modern .NET, target `net8.0`, `net10.0` or similar. A library can also list several targets.

</details>

### Q4. Why use `IHttpClientFactory`?

**Say this first:** It reuses the underlying handlers and refreshes them over time. So you avoid running out of sockets and stale DNS.

<details>
<summary>Deeper answer</summary>

It is also one place to set timeouts, headers and retry policies for each remote service.

</details>

**Follow-ups:**
- What is wrong with `new HttpClient()` in a `using` block?

**Avoid saying:** "Always dispose `HttpClient` after each call." That causes the socket problem.

### Q5. What changed with JSON in 3.0?

**Say this first:** `System.Text.Json` became the default. It is faster and stricter than `Newtonsoft.Json`.

<details>
<summary>Deeper answer</summary>

Loops in object graphs, custom converters and some date formats can behave differently. You can add `Newtonsoft.Json` back with a package while you migrate.

</details>

**Follow-ups:**
- How do you control property names?

### Q6. What is Kestrel, and why put a proxy in front?

**Say this first:** Kestrel is the built-in web server. A proxy can add TLS handling, load balancing and protection.

<details>
<summary>Deeper answer</summary>

On Windows the proxy is often IIS. On Linux it can be Nginx, or a cloud load balancer. Kestrel can also face the internet, if it is set up well.

</details>

**Follow-ups:**
- What is in-process hosting on IIS?

### Q7. What is a Worker Service?

**Say this first:** A template for background processes with no web pages. It can run as a Windows service or a Linux daemon.

<details>
<summary>Deeper answer</summary>

You write a class that inherits `BackgroundService` and loop until the token is cancelled. Settings reach it through the same options pattern as a web app.

</details>

**Follow-ups:**
- How do you use a scoped `DbContext` inside it?

## Common mistakes

- Saying .NET Core and .NET Framework are the same runtime.
- Creating a new `HttpClient` for every call.
- Calling `.Result` on async code in request handling.
- Thinking `netstandard2.0` is a runtime. It is only a list of APIs.
- Staying on 3.1 because "it works". It gets no security fixes.

## Remember this

- Core 1.0 came in 2016; 3.1 was the last with the Core name.
- Then came .NET 5.
- 1.0, 2.1 and 3.1 were the LTS releases.
- `netstandard2.0` bridges Framework and modern .NET.
- All Core versions are out of support.
