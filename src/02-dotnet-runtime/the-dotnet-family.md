# The .NET family

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An interviewer asks, "Which .NET do you work on?" You say ".NET 4.6.1". The next question is, "So how is that different from .NET 8?" Many people stop here, because the names are confusing.

There is .NET Framework, .NET Core, .NET 5 and later, .NET Standard, Mono, Xamarin and MAUI. They share a language and many class names. But they run in different places and have different futures. You need a clear map of the family to answer with confidence.

## The idea in plain words

Think of Indian Railways and the Metro. Both carry people. Both use tracks, stations and tickets. But the old railway line is fixed, and only a few new stations get added. The Metro is new, fast, and grows every year.

- **.NET Framework** is the old railway line. It still runs, but it only gets repairs. It runs only on Windows.
- **.NET (Core)** is the Metro. It is new, fast and open source. It runs on Windows, Linux and macOS.
- **.NET Standard** is the common rule book. A library written to the rule book works on both lines.
- **Mono** is a smaller line built for phones and games. Today it lives on inside .NET for mobile and the browser.

**The .NET family** is a group of runtimes that all run C# code. A **runtime** is the engine that loads your compiled code and runs it. Each member has its own runtime and its own set of class libraries.

## How it works

1. **.NET Framework (2002 to today).** It was the first member. It runs only on Windows. It gave us WebForms, ASP.NET MVC 5, Web API 2, WCF, WPF and WinForms. The last version is 4.8.1. Microsoft will fix security bugs in it, but it gets no new features.
2. **.NET Core (2016 to 2019).** Microsoft rebuilt .NET from scratch. It is **cross-platform**, which means it runs on Windows, Linux and macOS. It is open source and much faster. Versions went from 1.0 to 3.1.
3. **.NET 5 and later (2020 onwards).** Microsoft dropped the word "Core" and skipped version 4. They skipped 4 so people would not confuse it with .NET Framework 4.x. Since then there is one new version every November: .NET 5, 6, 7, 8, 9, 10, 11 and so on.
4. **.NET Standard (2016 to 2018).** It is not a runtime. It is a list of APIs. A library that targets .NET Standard 2.0 can run on .NET Framework and on .NET Core. The last version is 2.1. Today you target .NET versions such as `net8.0` instead.
5. **Mono and Xamarin.** Mono was an open source copy of .NET Framework for Linux. Xamarin used Mono to run C# on Android and iOS. Unity, the game engine, also uses Mono.
6. **MAUI.** **.NET MAUI** (Multi-platform App UI) replaced Xamarin.Forms. It builds Android, iOS, Windows and macOS apps from one code base. It came out in 2022, on .NET 6.

```mermaid
flowchart LR
    F[".NET Framework 1.0 to 4.8.1<br/>Windows only"] -->|"fixes only, no new features"| F48["4.8.1, the last version"]
    C[".NET Core 1.0 to 3.1<br/>cross-platform"] --> N5[".NET 5"]
    N5 --> N6[".NET 6 ... .NET 10, .NET 11"]
    M["Mono / Xamarin"] -->|"merged in"| N6
    S[".NET Standard 2.0"] -.->|"one library for both"| F
    S -.-> C
```

## Code you would write at work

The **target framework** tells the build which .NET your project runs on. You set it in the `.csproj` file.

A new web API on .NET 10 (SDK-style project):

```xml
<!-- MyApi.csproj : runs on .NET 10, on Windows or Linux -->
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
  </PropertyGroup>
</Project>
```

A shared library that both your old .NET Framework 4.6.1 app and a new .NET 10 app can use:

```xml
<!-- Billing.Core.csproj : one DLL, used by old and new apps -->
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <!-- Builds two DLLs: one for .NET Standard 2.0, one for .NET 10 -->
    <TargetFrameworks>netstandard2.0;net10.0</TargetFrameworks>
  </PropertyGroup>
</Project>
```

The old style of the same setting, in a classic .NET Framework project:

```xml
<!-- Old-style .csproj, .NET Framework 4.6.1 -->
<TargetFrameworkVersion>v4.6.1</TargetFrameworkVersion>
```

You can check at run time which runtime is running your code:

```csharp
using System.Runtime.InteropServices;

// Prints something like ".NET Framework 4.8.xxxx.0" or ".NET 10.0.x"
Console.WriteLine(RuntimeInformation.FrameworkDescription);
```

`RuntimeInformation` exists in .NET Framework 4.7.1 and later, and in all .NET Core versions.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 4.8.1 | Windows only. Installed once per machine and shared by all apps. Home of WebForms, MVC 5, Web API 2, WCF, EF6. | "We are on .NET Framework 4.6.1. It is Windows only and gets only security fixes now." |
| .NET Framework 4.5.2, 4.6, 4.6.1 | Microsoft ended support for these three on 26 April 2022. Apps still run, but get no security fixes. | "4.6.1 is out of support, so the safe move is 4.8 or 4.8.1, and later a move to modern .NET." |
| .NET Core 1.0 to 3.1 | New, cross-platform, open source runtime. Each app can carry its own runtime. 3.0 added WinForms and WPF on Windows. | "Core was the rewrite. 3.1 was the last version called Core." |
| .NET Standard 2.0 and 2.1 | A list of APIs, not a runtime. 2.0 works on .NET Framework 4.6.1 and later and on .NET Core 2.0 and later. 2.1 does not work on .NET Framework. | "We put shared code in a .NET Standard 2.0 library so old and new apps could use it." |
| .NET 5 to .NET 11 | One .NET. A new version every November. Even numbers are LTS (long-term support). | "Today the supported versions are .NET 10, which is LTS, and .NET 11, which is STS." |

Microsoft supports .NET Standard 2.0 on .NET Framework 4.6.1, but it works best on 4.7.2 and later. On 4.6.1, extra DLLs get copied and binding problems are common.

## Interview questions

### Q1. What is the difference between .NET Framework and .NET Core (or .NET 5 and later)?

**Say this first:** .NET Framework runs only on Windows and gets only fixes now. .NET Core, and .NET 5 and later, is the new cross-platform, open source runtime. It is faster and gets new features every year.

<details>
<summary>Deeper answer</summary>

- **Platform:** Framework is Windows only. Modern .NET runs on Windows, Linux and macOS, and in Docker containers.
- **Install:** Framework is installed once per machine, and every app shares it. Modern .NET can be installed side by side, or shipped inside the app (self-contained).
- **Web:** Framework has System.Web (WebForms, MVC 5, Web API 2) hosted in IIS. Modern .NET has ASP.NET Core with its own web server, **Kestrel**, which can run behind IIS, Nginx or Azure App Service.
- **Missing in modern .NET:** WebForms, WCF server (there is a community port called CoreWCF), .NET Remoting and AppDomains for isolation.
- **Speed:** modern .NET is much faster, because of a new JIT, Span-based APIs and better GC.

</details>

**Follow-ups:**
- Can you run ASP.NET Core on .NET Framework? (Only ASP.NET Core 2.x could. Newer versions need modern .NET.)
- What do you lose when you move a WebForms app?

**Avoid saying:** ".NET Core is a lighter version of .NET Framework." It is a separate rewrite, and it is now the main line.

### Q2. What is .NET Standard, and is it still needed?

**Say this first:** .NET Standard is a list of APIs that every .NET runtime promises to have. A library that targets .NET Standard 2.0 runs on both .NET Framework and .NET Core. For new code, you target a .NET version like `net10.0`, but `netstandard2.0` is still useful when old Framework apps must share the library.

<details>
<summary>Deeper answer</summary>

Think of .NET Standard as an interface and each runtime as a class that implements it. Version 2.0 is the most useful because .NET Framework 4.6.1 and later support it. Version 2.1 added things like `Span<T>` support, but .NET Framework never implemented 2.1. Microsoft said there will be no new .NET Standard versions. A common setup today is multi-targeting: `<TargetFrameworks>netstandard2.0;net10.0</TargetFrameworks>`.

</details>

**Follow-ups:**
- What is the difference between a .NET Standard library and a portable class library (PCL)? (PCL was the older, harder way to share code.)
- Why not target .NET Standard 2.1?

**Avoid saying:** ".NET Standard is a runtime." It is only a contract.

### Q3. Why is there no .NET 4? Why did .NET Core become .NET 5?

**Say this first:** Microsoft joined all .NET work into one product and called it .NET 5. They skipped 4 so nobody would confuse it with .NET Framework 4.x. They dropped "Core" because there was now only one main .NET.

<details>
<summary>Deeper answer</summary>

.NET 5 came in November 2020. It joined .NET Core, Mono and Xamarin work into one base class library and one SDK. ASP.NET Core and EF Core kept the word "Core" in their names, so you still say "ASP.NET Core 8" and "EF Core 8".

</details>

**Follow-ups:**
- Is ASP.NET Core 8 the same as .NET 8? (ASP.NET Core 8 is the web framework that ships with .NET 8.)
- How often does a new .NET version come out? (Every November.)

**Avoid saying:** "We use .NET Core 8." The name is .NET 8. Only ASP.NET Core and EF Core keep "Core".

### Q4. What are Mono, Xamarin and MAUI?

**Say this first:** Mono was an open source version of .NET for Linux, and later for phones. Xamarin used Mono to build Android and iOS apps in C#. .NET MAUI replaced Xamarin.Forms and builds mobile and desktop apps from one code base.

<details>
<summary>Deeper answer</summary>

Microsoft bought Xamarin in 2016. Support for Xamarin ended in May 2024, so mobile teams moved to .NET MAUI. Mono still runs inside modern .NET in some places, such as on mobile and for Blazor WebAssembly in the browser. The game engine Unity also uses a Mono-based runtime.

</details>

**Follow-ups:**
- What is Blazor, and where does Blazor WebAssembly run? (In the browser, on a .NET runtime built for WebAssembly.)
- MAUI vs WPF for a Windows-only desktop app?

**Avoid saying:** "Mono is dead." It was folded into .NET and still powers mobile and browser scenarios.

### Q5. Your project is on .NET Framework 4.6.1. What would you suggest?

**Say this first:** 4.6.1 went out of support in April 2022. So the first safe step is to move to .NET Framework 4.8 or 4.8.1, which is mostly a config change. The long-term step is to move to the current LTS .NET, one module at a time.

<details>
<summary>Deeper answer</summary>

1. **Short term:** change the target to 4.8, run all tests, fix any binding redirects. This gives security fixes again.
2. **Prepare:** move shared code into `netstandard2.0` libraries. Move from `packages.config` to `PackageReference`.
3. **Check:** run the .NET Upgrade Assistant or the API analyzers to find APIs that do not exist in modern .NET.
4. **Move step by step:** use the **strangler pattern**. New APIs go into an ASP.NET Core app. A proxy such as YARP sends some routes to the new app and the rest to the old app. Over time, the old app shrinks.

WebForms and WCF server code take the most effort. WebForms pages usually get rewritten, for example as Angular screens with a Web API behind them.

</details>

**Follow-ups:**
- What is the hardest part to move from .NET Framework?
- How do you handle `System.Web` dependencies in shared code?

**Avoid saying:** "We should rewrite the whole app in .NET 10 at once." Big rewrites are risky. Interviewers like step-by-step plans.

### Q6. Which .NET versions are supported right now?

**Say this first:** In late 2026, the supported modern versions are .NET 10, which is LTS, and .NET 11, which is STS. .NET 8 and .NET 9 reached end of support in November 2026. On the Framework side, 4.8 and 4.8.1 are the safe choices.

<details>
<summary>Deeper answer</summary>

LTS means long-term support: 3 years. STS means standard-term support: now 24 months. You always need the latest monthly patch to stay supported. See the page [Support lifecycle: LTS, STS and end-of-support dates](support-lifecycle-lts-sts-and-end-of-support-dates.md) for the full table.

</details>

**Follow-ups:**
- What is the difference between LTS and STS?
- How do you keep your Docker images patched?

**Avoid saying:** ".NET Framework is not supported any more." 4.8 and 4.8.1 are still supported as part of Windows.

## Mistakes in real projects

1. **Saying ".NET Core 6" or ".NET Core 8" in documents.** It confuses people. Fix: write ".NET 8" for the runtime and "ASP.NET Core 8" for the web framework.
2. **Staying on 4.6.1 because "it works".** It has had no security fixes since April 2022. Fix: move to 4.8 or 4.8.1 first. It is usually a small change.
3. **Targeting .NET Standard 2.0 from a 4.6.1 app and getting "could not load file" errors.** 4.6.1 needs many extra shim DLLs. Fix: move the app to 4.7.2 or later, where support is built in.
4. **Creating new libraries on .NET Standard when no old app needs them.** You lose newer APIs. Fix: target the current LTS, like `net10.0`, unless a Framework app must use the library.
5. **Planning a "big bang" rewrite.** It takes too long and the business stops getting features. Fix: move one area at a time.

## Compare with

| | .NET Framework 4.8.x | .NET 10 (modern .NET) |
| --- | --- | --- |
| Runs on | Windows only | Windows, Linux, macOS, containers |
| New features | No, only fixes | Yes, every November |
| Web stack | System.Web: WebForms, MVC 5, Web API 2 | ASP.NET Core: MVC, Web API, Razor Pages, Blazor, minimal APIs |
| Install | One per machine, shared | Side by side, or inside the app |
| Source code | Reference source only | Open source on GitHub |
| Data access | EF6, ADO.NET | EF Core, ADO.NET (EF6 also runs on modern .NET) |

## Where I used this

- Which .NET does your current project use, and why has it not moved yet?
- Did you ever share a library between an old Framework app and a new .NET app? How did you set the target?
- Have you upgraded a project from one .NET version to another? What broke?
- If you had to plan a move from 4.6.1 to .NET 10, which module would you move first, and why?

## Remember this

- .NET Framework = Windows only, fixes only, last version 4.8.1.
- .NET Core became .NET 5; one new version every November; even numbers are LTS.
- .NET Standard is a list of APIs, not a runtime; 2.0 is the useful one.
- 4.6.1 lost support in April 2022; move to 4.8 or 4.8.1 first.
- Say ".NET 10", but "ASP.NET Core 10" and "EF Core 10".
