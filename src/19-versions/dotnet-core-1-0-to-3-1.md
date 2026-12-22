# .NET Core 1.0 to 3.1

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET Core was the new, cross-platform and open source rewrite that later became today's .NET.

## Release facts

| Version | Released | Type | End of support |
| --- | --- | --- | --- |
| 1.0 | June 2016 | STS | June 27, 2019 |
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

## Remember this

- Core 1.0 came in 2016; 3.1 was the last with the Core name.
- Then came .NET 5.
- 2.1 and 3.1 were the LTS releases.
- `netstandard2.0` bridges Framework and modern .NET.
- All Core versions are out of support.
