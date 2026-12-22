# Native AOT and trimming for APIs

> Type: A · Level: Senior · Asked in: backend, lead · Checked on: 2026-12-22

## Why this exists

Your team runs a small "price check" API in Azure Container Apps. It scales to zero at night to save money. In the morning the first user waits a few seconds while the container starts and .NET compiles code. The image is also large, so each new copy takes time to pull.

You want the API to start in a fraction of a second and use less memory. You also want a small image with fewer files to patch. Native AOT and trimming are built for this. They come with rules, and interviewers want to know if you understand those rules.

## The idea in plain words

Think of a tiffin service. One cook makes fresh food at your door each day: he brings a gas stove and every spice he might need. That is flexible, but setting up takes time. Another service cooks in its own kitchen in the morning. It packs only what you ordered into a tiffin box. Opening the box is instant, and there is nothing extra to carry. But you cannot ask for a new dish at the door.

- The cook at your door is the **JIT compiler**. It turns code into machine code while the app runs.
- The ready tiffin is **Native AOT**. The code is compiled to machine code before the app ships.
- Packing only what you ordered is **trimming**. Unused code is removed.
- "No new dish at the door" is the main rule. Code that the compiler could not see ahead of time, like heavy reflection, may not work.

**Native AOT** (ahead-of-time compilation) means `dotnet publish` compiles your app straight to native machine code for one operating system and CPU. The result runs with no .NET runtime installed and no JIT.

**Trimming** means the publish step removes classes and methods your app never uses. It makes the output smaller. Native AOT always trims.

## How it works

1. **You turn it on.** Add `<PublishAot>true</PublishAot>` to the `.csproj`. Your code still builds and runs with the JIT during development, so debugging is normal.
2. **Analyzers warn you early.** With AOT on, the build shows warnings for code that may break. Trim warnings start with `IL2`, like `IL2026`. AOT warnings start with `IL3`, like `IL3050`.
3. **Source generators replace reflection.** A **source generator** is a compiler plug-in that writes C# code at build time. ASP.NET Core uses them for minimal API endpoints, JSON and configuration binding. So the work reflection would do at run time is done at build time.
4. **The trimmer walks the code.** It starts at `Main` and follows every call it can see. Code it never reaches is removed.
5. **The AOT compiler makes machine code.** You publish for one target, called a **runtime identifier (RID)**, like `linux-x64` or `win-x64`. The output is one native file plus a few small extras.
6. **The app runs.** There is no JIT and no loading of IL code. Startup is fast and memory is low.

```mermaid
flowchart LR
    S[C# source] --> SG[Source generators: endpoints, JSON, config]
    SG --> IL[IL code]
    IL --> T[Trimmer removes unused code]
    T --> AOT[AOT compiler for one RID]
    AOT --> N[Single native file, no runtime needed]
```

What you get, and what you give up:

| You get | You give up |
| --- | --- |
| Much faster startup | Longer publish time |
| Lower memory use | One build per OS and CPU |
| Small output, no runtime to install | No runtime code generation, like `Reflection.Emit` |
| Smaller attack surface in the container | No loading of plug-in DLLs at run time |
| Good fit for scale-to-zero and serverless | Peak speed can be a little lower than JIT, which tunes hot code while running |

## Code you would write at work

The project file. This is close to what the `dotnet new webapiaot` template (.NET 8 and later) creates:

```xml
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <Nullable>enable</Nullable>
    <PublishAot>true</PublishAot>                       <!-- compile to native code on publish -->
    <InvariantGlobalization>true</InvariantGlobalization> <!-- no culture data: smaller, but see Mistakes -->
  </PropertyGroup>
</Project>
```

`Program.cs` for an AOT minimal API. JSON uses a source-generated context instead of reflection:

```csharp
// ASP.NET Core 8 and later, Native AOT
using System.Text.Json.Serialization;

var builder = WebApplication.CreateSlimBuilder(args);   // smaller host with fewer default features

// Put our generated JSON code first, so the serializer does not need reflection.
builder.Services.ConfigureHttpJsonOptions(options =>
    options.SerializerOptions.TypeInfoResolverChain.Insert(0, AppJsonContext.Default));

var app = builder.Build();

var prices = app.MapGroup("/api/prices");
prices.MapGet("/{sku}", (string sku) =>
    sku == "PEN-01" ? Results.Ok(new Price(sku, 10.5m)) : Results.NotFound());

app.Run();

public record Price(string Sku, decimal Amount);

// The generator writes serializer code for every type listed here at build time.
[JsonSerializable(typeof(Price))]
internal partial class AppJsonContext : JsonSerializerContext { }
```

Publish for Linux. Run this on Linux, or in a Linux container, because AOT does not compile across operating systems:

```bash
# Output: bin/Release/net8.0/linux-x64/publish/
dotnet publish -c Release -r linux-x64
```

A small Docker image. An AOT app needs only the OS libraries, not the .NET runtime:

```dockerfile
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
RUN apt-get update && apt-get install -y clang zlib1g-dev   # native toolchain for AOT
WORKDIR /src
COPY . .
RUN dotnet publish -c Release -r linux-x64 -o /app

FROM mcr.microsoft.com/dotnet/runtime-deps:8.0   # OS libraries only, no runtime
WORKDIR /app
COPY --from=build /app .
ENTRYPOINT ["./PriceApi"]
```

When you must use reflection, tell the trimmer what to keep. `DynamicallyAccessedMembers` says "keep the public properties of this type":

```csharp
using System.Diagnostics.CodeAnalysis;

public static class CsvWriter
{
    // Without the attribute, the trimmer might remove properties it thinks are unused.
    public static string Header(
        [DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.PublicProperties)] Type type)
        => string.Join(",", type.GetProperties().Select(p => p.Name));
}
```

For a class library you share with AOT apps, add `<IsAotCompatible>true</IsAotCompatible>`. It turns on the trim and AOT analyzers, so problems show at build time.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | No Native AOT and no trimming. **NGen** (`ngen.exe`) precompiles assemblies into native images to start faster. The full .NET Framework must still be installed, and the JIT stays as a fallback. | "On .NET Framework the closest thing was NGen. It still needed the framework on the server." |
| .NET Core 3.0 to .NET 6 | Trimming (`PublishTrimmed`) for self-contained apps, marked experimental at first. **ReadyToRun** (`PublishReadyToRun`) precompiles code but keeps the JIT. No supported Native AOT for apps. | "We used ReadyToRun to start faster. Native AOT was not ready." |
| .NET 7 | Native AOT is supported for console apps. Not for ASP.NET Core. | "AOT came first for console apps." |
| .NET 8 | Native AOT for ASP.NET Core: minimal APIs, gRPC and worker services. New `webapiaot` template, `CreateSlimBuilder` and the Request Delegate Generator. MVC controllers, Razor Pages and Blazor Server are not supported. EF Core is not supported yet. | "From .NET 8 we can ship minimal APIs as Native AOT. Controllers are still out." |
| .NET 9 | Wider support. EF Core 9 adds experimental AOT support with precompiled queries. SignalR gains partial support. Check the docs for the exact list. | "Support grows each release, but I check the compatibility table first." |
| .NET 10 and later | Same model. More libraries are marked AOT-compatible. MVC controllers are still not supported as far as I know. Check the docs for your version. | "I check the official compatibility list before I choose AOT for a service." |

## Interview questions

### Q1. What is Native AOT in .NET?

**Say this first:** Native AOT compiles a .NET app to native machine code at publish time, for one OS and CPU. The app then runs without the JIT and without the .NET runtime installed. It starts much faster and uses less memory.

<details>
<summary>Deeper answer</summary>

Normally .NET ships **IL** (intermediate language), and the JIT turns it into machine code while the app runs. With Native AOT, the compiler does that before you ship. The output also includes a small runtime with the garbage collector, so memory is still managed.

Because the compiler must see all code ahead of time, some features cannot work. You cannot generate code at run time with `Reflection.Emit`. You cannot load new assemblies with `Assembly.LoadFrom`. Heavy reflection needs help from attributes or source generators.

</details>

**Follow-ups:**
- Does a Native AOT app still have a garbage collector? (Yes.)
- Can you debug a Native AOT app? (Yes, you debug normally with the JIT during development. The native build has its own symbols.)

**Avoid saying:** "AOT means the app has no runtime at all." It has a small built-in runtime with the GC. It does not need a separate one installed.

### Q2. When would you use Native AOT for an API, and when not?

**Say this first:** I use it when startup time, memory or image size matters most. Examples are scale-to-zero containers, serverless functions and many small microservices. I avoid it for large apps with MVC controllers, EF Core heavy data access or reflection-heavy libraries.

<details>
<summary>Deeper answer</summary>

Good fits:

- An API in Azure Container Apps that scales to zero, where cold start matters.
- Many small services on AKS, where memory per pod drives cost.
- CLI tools and small worker services.

Poor fits:

- An MVC app with controllers and Razor views. These are not supported.
- An app that depends on EF Core features that are not AOT-ready, or on libraries like Newtonsoft.Json and some mappers that use reflection.
- A long-running, CPU-heavy API. The JIT can tune hot code while it runs (this is called **Dynamic PGO**), so peak speed can be a little higher without AOT.

Measure before you decide. Compare startup time, memory and requests per second with and without AOT.

</details>

**Follow-ups:**
- What would you try before AOT? (ReadyToRun, a smaller base image, keeping one instance warm.)
- How do you measure startup time in Azure?

**Avoid saying:** "AOT is always faster, so we should use it everywhere." It starts faster. It is not always faster at peak load, and it limits which libraries you can use.

### Q3. What is trimming, and why does reflection break it?

**Say this first:** Trimming removes code that the app never uses, so the output is smaller. The trimmer finds used code by following calls from `Main`. Reflection picks types and members by name at run time, so the trimmer cannot see that use and may remove what you need.

<details>
<summary>Deeper answer</summary>

Example: `Type.GetType("MyApp.Reports.PdfReport")` loads a class by its name in a string. The trimmer sees no direct use of `PdfReport`, so it may remove it. At run time `GetType` returns `null`.

Fixes, from best to worst:

1. Replace reflection with normal code or a source generator.
2. Use `[DynamicallyAccessedMembers]` on `Type` parameters, so the trimmer keeps the needed members.
3. Mark your own method with `[RequiresUnreferencedCode]`. This passes the warning up to callers, so they know it is unsafe.
4. Keep the code with `[DynamicDependency]` or a trimmer roots file. Use this only as a last step.

</details>

**Follow-ups:**
- What does warning IL2026 mean? (A method marked `RequiresUnreferencedCode` is called. It may break after trimming.)
- Can you trim a framework-dependent app? (No. Trimming works on self-contained apps.)

**Avoid saying:** "Just ignore trim warnings, they are only warnings." Each warning is a place that may fail at run time in production.

### Q4. What is the difference between JIT, ReadyToRun and Native AOT?

**Say this first:** JIT compiles IL to machine code while the app runs. ReadyToRun precompiles most code at publish time but keeps the JIT and the full runtime, so everything still works. Native AOT compiles everything ahead of time and removes the JIT, which gives the fastest start but adds limits.

<details>
<summary>Deeper answer</summary>

| | JIT (default) | ReadyToRun | Native AOT |
| --- | --- | --- | --- |
| When code is compiled | At run time | Mostly at publish, JIT for the rest | All at publish |
| Needs .NET runtime | Yes | Yes, or self-contained | No |
| Startup | Slowest | Faster | Fastest |
| Works with MVC, EF Core, reflection | Yes | Yes | Limited |
| File size | Small IL | Bigger than IL | Small single file |

ReadyToRun is a safe first step for any app, including MVC. Turn it on with `<PublishReadyToRun>true</PublishReadyToRun>` and a RID.

</details>

**Follow-ups:**
- What is tiered compilation? (The JIT first makes quick code, then recompiles hot methods with more optimisation.)
- What did .NET Framework have instead? (NGen.)

**Avoid saying:** "ReadyToRun and Native AOT are the same." ReadyToRun keeps the JIT and has no AOT limits.

### Q5. What parts of ASP.NET Core do not work with Native AOT?

**Say this first:** In .NET 8, MVC controllers, Razor Pages and Blazor Server are not supported. Minimal APIs, gRPC and worker services are supported. EF Core is not ready in .NET 8 and is experimental from EF Core 9, so I check the docs before using it.

<details>
<summary>Deeper answer</summary>

Fully or partly supported: minimal APIs, authentication (partly), authorization, CORS, health checks, rate limiting, output caching, static files, WebSockets and logging. Session and SPA hosting are not supported. Check the compatibility table in the docs for your version.

Other things to know:

- `CreateSlimBuilder` leaves out some defaults, such as HTTPS setup in Kestrel, HTTP/3 and regex route constraints. You can add them back if needed. In Azure, HTTPS often ends at the gateway, so this is fine.
- Any NuGet package you use must be AOT-safe. The build warns when it is not.
- For SQL Server data access, teams often use Dapper with its AOT source generator, or plain ADO.NET. Test your data access library in an AOT build early.

</details>

**Follow-ups:**
- How would you move a controller-based API to AOT? (Move endpoints to minimal APIs first.)
- What is the Request Delegate Generator? (A source generator that writes the minimal API endpoint code at build time.)

**Avoid saying:** "Everything in ASP.NET Core works, it is just faster." Controllers do not work, and that is the first thing interviewers check.

### Q6. Why do you need JSON source generation with Native AOT?

**Say this first:** By default, System.Text.Json uses reflection to read and write object properties at run time. With Native AOT, that reflection may fail or get trimmed away. A `JsonSerializerContext` with `[JsonSerializable]` makes the compiler write the serializer code at build time, so no reflection is needed.

<details>
<summary>Deeper answer</summary>

You list every type the API reads or writes:

```csharp
[JsonSerializable(typeof(Price))]
[JsonSerializable(typeof(List<Price>))]   // lists need their own entry
internal partial class AppJsonContext : JsonSerializerContext { }
```

Then you insert `AppJsonContext.Default` into `TypeInfoResolverChain`. If you forget a type, you get an error at run time when that type is sent. So test every endpoint in the published AOT build.

Source generation also helps normal JIT apps. It speeds up startup and the first call.

</details>

**Follow-ups:**
- Can you use Newtonsoft.Json in an AOT app? (Not safely. It depends on reflection.)
- What happens if you forget a type in the context?

**Avoid saying:** "JSON does not work in AOT." It works, with source generation.

### Q7. You see warnings IL2026 and IL3050 after turning on AOT. What do you do?

**Say this first:** IL2026 means some code may break when trimmed. IL3050 means some code needs to generate code at run time, which AOT cannot do. I treat both as bugs. I find which call or package causes each one and replace it, or fix it with the right attributes.

<details>
<summary>Deeper answer</summary>

Steps I follow:

1. Publish once with AOT on and collect all warnings.
2. Group them by package. A warning inside a NuGet package often means that package is not AOT-ready. Look for a newer version or another library.
3. For my own code, replace reflection with direct code or a source generator.
4. If a method must stay dynamic, mark it with `[RequiresUnreferencedCode]` or `[RequiresDynamicCode]`. Then callers see the warning too.
5. Make the CI build fail on these warnings, so new ones cannot come in. `<TreatWarningsAsErrors>` or `WarningsAsErrors` for the IL codes does this.

</details>

**Follow-ups:**
- What does `[RequiresDynamicCode]` mean?
- How do you check a library before adding it? (Look for `IsAotCompatible` and test a small AOT publish.)

**Avoid saying:** "We suppressed the warnings, and it worked on my machine." AOT failures often show only on rare code paths.

### Q8. How would you build and deploy a Native AOT API to Azure with Azure DevOps?

**Say this first:** I build on a Linux agent or inside a Linux SDK container, because AOT does not compile across operating systems. I publish for `linux-x64`, copy the file into a small `runtime-deps` image, and push it to Azure Container Registry. Then I deploy it to Azure Container Apps or AKS.

<details>
<summary>Deeper answer</summary>

Pipeline steps:

1. Use the `ubuntu-latest` hosted agent.
2. Run tests with the normal JIT build first. Tests are faster that way.
3. Build the Docker image with a multi-stage Dockerfile. The SDK stage installs `clang` and `zlib1g-dev` and runs `dotnet publish -r linux-x64`.
4. Push the image to Azure Container Registry with the Docker task.
5. Deploy to Azure Container Apps.
6. Run a smoke test against the deployed app, because some AOT problems appear only at run time.

For a Windows target, publish on a Windows agent with the Visual Studio C++ build tools installed.

</details>

**Follow-ups:**
- Why run a smoke test after deploy? (Missing JSON types or trimmed members fail only when called.)
- What base image would you use, and why? (`runtime-deps`, since the runtime is inside the native file.)

**Avoid saying:** "We build on a Windows agent and deploy to Linux." AOT publish must run on the same OS family as the target.

### Q9. Can you use Native AOT with .NET Framework 4.x?

**Say this first:** No. Native AOT and trimming are for modern .NET only. On .NET Framework the closest tool is NGen. It precompiles assemblies into native images on the server, but it still needs the full .NET Framework and keeps the JIT.

<details>
<summary>Deeper answer</summary>

NGen runs on the target machine, often during install, with `ngen.exe install MyApp.exe`. It stores native images in a cache. If an image becomes invalid after an update, .NET falls back to the JIT. NGen helps desktop apps start faster. For ASP.NET on IIS it was used less, because app pools stay warm.

If a .NET Framework team needs fast cold start, the real path is to move the service to modern .NET first. Then try ReadyToRun, and Native AOT later for small minimal APIs.

</details>

**Follow-ups:**
- What was .NET Native? (An AOT compiler for UWP apps, not for web apps.)
- How did you keep IIS apps warm? (Application Initialization and an always-running app pool.)

**Avoid saying:** "We can turn on PublishAot in our 4.6.1 project." The property does nothing there.

## Mistakes in real projects

1. **The API returns 500 only in production.** A response type is missing from the `JsonSerializerContext`, and local tests ran with the JIT. Fix: run integration tests or a smoke test against the published AOT build.
2. **Trim warnings suppressed to make the build green.** A config class loses its properties and settings stay empty. Fix: treat IL2xxx and IL3xxx warnings as errors in CI.
3. **Turning on AOT for an MVC project.** Controllers do not work, and the team loses days. Fix: check the compatibility table first, or move to minimal APIs.
4. **`InvariantGlobalization` breaks formatting or data access.** Culture-specific formats, like Indian rupee formatting, stop working. Some older SQL Server client versions also fail in this mode. Fix: set it to `false` if you need cultures, and test your data access.
5. **Building on Windows for a Linux container.** The publish fails or produces the wrong file. Fix: build inside a Linux SDK container or on a Linux agent.

## Compare with

| | Native AOT | ReadyToRun |
| --- | --- | --- |
| JIT at run time | None | Yes, for the rest of the code and for tuning |
| Needs the .NET runtime | No | Yes, unless self-contained |
| Works with MVC and EF Core | No, or limited | Yes |
| Startup | Fastest | Faster than plain JIT |
| Risk of run-time surprises | Higher, from trimming and reflection | Low |
| Effort to adopt | Medium to high | One line in the `.csproj` |

## Where I used this

- Did any of your services have slow cold starts? Which hosting was it: IIS, App Service, Container Apps or Functions?
- Did you ever try ReadyToRun, trimming or AOT? What did you measure before and after?
- Which libraries in your current project would block AOT? Think of mappers, JSON libraries and data access.
- If you had to pick one service from your system for AOT, which one would you pick, and why?

## Remember this

- Native AOT compiles to machine code at publish time. No JIT, no runtime install, fast start, low memory.
- Turn it on with `<PublishAot>true</PublishAot>`. Publish per RID, on the same OS family.
- Trimming removes unused code. Reflection hides use from the trimmer, so it can break things.
- .NET 8: minimal APIs, gRPC and workers are supported. MVC controllers are not. Use JSON source generation.
- .NET Framework has no AOT. NGen was the closest. ReadyToRun is the safe middle step on modern .NET.
