# .NET Standard and multi-targeting

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your company has one big `Billing.Core` library with tax rules, discount logic and validation. The old MVC 5 app on .NET Framework 4.8 uses it. Now a new .NET 10 API also needs the same rules.

You do not want two copies of the tax rules. Two copies drift apart, and one day a customer gets two different bills. You need one library that both apps can use. That is the job of **.NET Standard** and **multi-targeting**.

## The idea in plain words

Think of a standard mobile charger, like USB-C. A phone maker who follows the USB-C rule knows the charger fits many phones. They do not build a different charger for each brand.

- The USB-C rule is **.NET Standard**. It is a list of APIs that many .NET runtimes promise to have.
- The phones are the runtimes: **.NET Framework**, **.NET Core and .NET 5+**, Mono and Xamarin.
- Your library is the charger. Built to the rule, it fits every runtime that follows the rule.

Sometimes you want a charger with two plugs: one for an old phone and one for a new phone. That is **multi-targeting**. One project builds two DLLs, one for each runtime, from the same code.

- **.NET Standard:** a specification, a list of APIs. A library that targets `netstandard2.0` runs on any runtime that supports .NET Standard 2.0.
- **Multi-targeting:** one project targets several frameworks, like `net48` and `net10.0`, and builds a separate DLL for each.

## How it works

1. **A target framework moniker (TFM)** is the short name of a framework in the project file, like `net48`, `netstandard2.0` or `net10.0`.
2. **.NET Standard 2.0** is supported by .NET Framework 4.6.1 and later, .NET Core 2.0 and later, all of .NET 5+, Mono and Unity. It is the widest choice.
3. **.NET Standard 2.1** adds more APIs, like `Span<T>` in more places. But .NET Framework does not support it at all. So it does not help you share code with an old app.
4. **There is no .NET Standard 2.2.** From .NET 5, Microsoft stopped making new .NET Standard versions. A library that targets `net8.0` runs on .NET 8 and every later version.
5. **4.6.1 is a weak spot.** It supports .NET Standard 2.0 only through many extra helper DLLs, called **facades**. This often causes missing-DLL and binding redirect errors. Microsoft recommends .NET Framework 4.7.2 or later for using .NET Standard 2.0 libraries.
6. **Multi-targeting** uses `<TargetFrameworks>` (plural) in an SDK-style project. The build runs once per target. A NuGet package then holds one DLL per target, such as `lib/net48` and `lib/net10.0`. NuGet picks the nearest match for each app.
7. **Different code per target** uses `#if` with symbols the SDK defines for you, like `NETFRAMEWORK`, `NET48`, `NETSTANDARD2_0`, `NET` and `NET8_0_OR_GREATER`.

```mermaid
flowchart TD
    L[Billing.Core library]
    L -->|targets netstandard2.0, one DLL| A[MVC 5 app on .NET Framework 4.8]
    L -->|same DLL| B[New API on .NET 10]
    M[Billing.Web.Shared library] -->|targets net48 and net10.0, two DLLs| A
    M --> B
```

How to choose:

- **Only plain C# logic?** Target `netstandard2.0`. One DLL, works everywhere.
- **Need APIs that differ, like `System.Web` on one side?** Multi-target `net48;net10.0`.
- **Only new apps will use it?** Target the current .NET, like `net10.0`.

## Code you would write at work

A shared library on .NET Standard 2.0. It must be an **SDK-style project**, the short project format that starts with `<Project Sdk=...>`:

```xml
<!-- Billing.Core.csproj: one DLL for the 4.8 app and the .NET 10 app -->
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>netstandard2.0</TargetFramework>
  </PropertyGroup>
  <ItemGroup>
    <!-- These packages support netstandard2.0, so both apps get the same DI and logging types -->
    <PackageReference Include="Microsoft.Extensions.DependencyInjection.Abstractions" Version="8.0.0" />
    <PackageReference Include="Microsoft.Extensions.Logging.Abstractions" Version="8.0.0" />
  </ItemGroup>
</Project>
```

A multi-targeted library. Note the plural `TargetFrameworks`:

```xml
<!-- Billing.Web.Shared.csproj: two DLLs, one for each runtime -->
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFrameworks>net48;net10.0</TargetFrameworks>
  </PropertyGroup>

  <!-- System.Web exists only on .NET Framework -->
  <ItemGroup Condition="'$(TargetFramework)' == 'net48'">
    <Reference Include="System.Web" />
  </ItemGroup>

  <!-- ASP.NET Core types exist only on modern .NET -->
  <ItemGroup Condition="'$(TargetFramework)' == 'net10.0'">
    <FrameworkReference Include="Microsoft.AspNetCore.App" />
  </ItemGroup>
</Project>
```

Different code per target with `#if`:

```csharp
public static class HashHelper
{
    public static string ToHex(byte[] bytes)
    {
#if NET5_0_OR_GREATER
        return Convert.ToHexString(bytes);                     // built in and fast on .NET 5 and later
#else
        return BitConverter.ToString(bytes).Replace("-", "");  // works on .NET Framework and netstandard2.0
#endif
    }
}
```

Both lines return the same text, for example `0AFF10`. The SDK defines `NET5_0_OR_GREATER` when you build for `net5.0` or later.

Build and test both targets in Azure DevOps. A Windows agent is the simple choice, because `net48` tests need Windows:

```yaml
pool:
  vmImage: 'windows-latest'
steps:
- task: UseDotNet@2
  inputs:
    version: '10.0.x'
- script: dotnet build Billing.sln -c Release      # builds net48 and net10.0
- script: dotnet test Billing.sln -c Release --no-build   # runs tests for each target
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| Before 2016: Portable Class Libraries (PCL) | You picked a set of platforms, and got only the APIs they all had. Hard to manage. | "PCLs came before .NET Standard. Nobody starts one today." |
| .NET Standard 1.0 to 1.6 | Small API sets, many NuGet packages to add. Rarely used now. | "1.x is old. Use 2.0 for wide support." |
| .NET Standard 2.0 (2017) | More than twice as many APIs as 1.x. Works on .NET Framework 4.6.1+, .NET Core 2.0+, and all .NET 5+. Best on .NET Framework 4.7.2+. | "We put shared logic in netstandard2.0 libraries, so 4.8 and .NET 10 apps used the same DLL." |
| .NET Standard 2.1 (2019) | More APIs. Supported by .NET Core 3.0+ and .NET 5+. Not by .NET Framework. | "2.1 does not help when one side is .NET Framework." |
| .NET 5 and later | No new .NET Standard versions. `net5.0`, `net8.0` and `net10.0` are the new targets. `NET8_0_OR_GREATER`-style symbols are available. | "For new code, I target net10.0. I use netstandard2.0 only to share with .NET Framework." |

## Interview questions

### Q1. What is .NET Standard?

**Say this first:** .NET Standard is a specification, a list of APIs that many .NET runtimes promise to support. It is not a runtime itself. A library that targets .NET Standard 2.0 can be used by .NET Framework, .NET Core, .NET 5+ and Mono apps.

<details>
<summary>Deeper answer</summary>

Before .NET Standard, sharing code across runtimes was hard. Portable Class Libraries worked but were confusing. .NET Standard made one simple, versioned list. Each runtime says which .NET Standard version it supports.

- .NET Framework 4.6.1+ supports 2.0, but works best from 4.7.2.
- .NET Core 2.0+ supports 2.0, and .NET Core 3.0+ supports 2.1.
- .NET 5+ supports both.

You cannot run a .NET Standard library by itself. You need an app on one of those runtimes.

</details>

**Follow-ups:**
- Can a .NET Standard project be an executable? (No, only a library.)
- What is a target framework moniker?

**Avoid saying:** ".NET Standard is a version of .NET, like .NET Core." It is a list of APIs, not a runtime.

### Q2. Which .NET Standard version should a shared library target?

**Say this first:** `netstandard2.0`, if any .NET Framework app must use it. It has the widest support. `netstandard2.1` does not work on .NET Framework, so it rarely helps in a migration.

<details>
<summary>Deeper answer</summary>

My rule:

- Shared with .NET Framework → `netstandard2.0`, or multi-target `net48;net10.0`.
- Only modern .NET apps → `net10.0`, the current LTS. You get the newest APIs and C# features.
- A public NuGet package for everyone → often `netstandard2.0` plus a modern target like `net8.0`, so modern apps get faster code.

</details>

**Follow-ups:**
- Why not always use `netstandard2.0`?
- Which C# version does a `netstandard2.0` project use by default? (C# 7.3.)

**Avoid saying:** "Always the newest .NET Standard." The newest one, 2.1, leaves out .NET Framework.

### Q3. What is multi-targeting, and when do you use it instead of .NET Standard?

**Say this first:** Multi-targeting means one project builds for several frameworks, like `net48` and `net10.0`. It makes one DLL per framework. I use it when the code must call different APIs on each runtime, such as `System.Web` on one side and ASP.NET Core on the other.

<details>
<summary>Deeper answer</summary>

| | `netstandard2.0` | Multi-target `net48;net10.0` |
| --- | --- | --- |
| DLLs | One | One per target |
| APIs | Only the common set | Each target gets its full API set |
| Code | Same everywhere | Can differ with `#if` |
| Build time | Fast | One build per target |

Multi-targeting also lets the modern build use faster APIs, like `Span<T>` methods. The old build keeps the slower but compatible code.

</details>

**Follow-ups:**
- What does the NuGet package look like for a multi-targeted library?
- How does NuGet choose which DLL an app gets? (The nearest compatible framework.)

**Avoid saying:** "Multi-targeting means the DLL runs on many frameworks." Each DLL is built for one framework.

### Q4. How do you write different code for different targets?

**Say this first:** I use `#if` with symbols the SDK defines, like `NETFRAMEWORK`, `NET48`, or `NET8_0_OR_GREATER`. In the project file, I use a `Condition` on `ItemGroup` to add references for only one target.

<details>
<summary>Deeper answer</summary>

Useful symbols:

- `NETFRAMEWORK` for any .NET Framework target, and `NET48` for 4.8 only.
- `NETSTANDARD2_0` for .NET Standard 2.0.
- `NET` for .NET 5 and later.
- `NET8_0_OR_GREATER` and similar for "this version or newer". They came with the .NET 5 SDK.

Keep `#if` blocks small. If a file has many of them, put each version in its own file and include it with a `Condition` in the project file.

</details>

**Follow-ups:**
- What does `NETCOREAPP` mean? (Any .NET Core or .NET 5+ target.)
- How do you avoid too many `#if` blocks? (Interfaces, with one class per target.)

**Avoid saying:** "We check the version at run time with `Environment.Version`." A run-time check cannot hide code that does not compile on one target.

### Q5. Why does .NET Framework 4.6.1 have problems with .NET Standard 2.0?

**Say this first:** 4.6.1 was released before .NET Standard 2.0. So it supports it only through many extra facade DLLs. These cause missing-DLL errors and binding redirect problems. Microsoft recommends 4.7.2 or later for .NET Standard 2.0 libraries.

<details>
<summary>Deeper answer</summary>

A **facade** is a small DLL that forwards types to where they really live. 4.6.1 needs dozens of them, such as `netstandard.dll` and many `System.*` files. Old-style projects with `packages.config` often copy the wrong versions. The error looks like "Could not load file or assembly System.Runtime" at run time.

From 4.7.2, the support is built in, so most of these problems go away. This is one more reason to move to 4.8 first.

</details>

**Follow-ups:**
- What is a binding redirect?
- What does `AutoGenerateBindingRedirects` do? (The build writes the redirects for you.)

**Avoid saying:** "4.6.1 does not support .NET Standard 2.0." It does, but badly.

### Q6. Is .NET Standard still useful after .NET 5?

**Say this first:** Yes, but only for one job: sharing code with .NET Framework or other old runtimes. For code used only by modern apps, target `net10.0` directly. Microsoft makes no new .NET Standard versions.

<details>
<summary>Deeper answer</summary>

.NET 5 unified the runtimes. A `net8.0` library runs on .NET 8, 9, 10 and later. So the reason for a separate API list is gone for new code. But many companies still run .NET Framework apps for years. While that is true, `netstandard2.0` is the bridge. Many Microsoft packages, like the `Microsoft.Extensions.*` packages, still target `netstandard2.0` for this reason.

</details>

**Follow-ups:**
- Can a `net10.0` app use a `netstandard2.0` library? (Yes.)
- Can a .NET Framework app use a `net10.0` library? (No.)

**Avoid saying:** ".NET Standard is dead, never use it." It is still the right choice during a migration.

### Q7. Can you multi-target an ASP.NET MVC 5 web project?

**Say this first:** Not in a supported way. MVC 5 web projects use the old project format, and SDK-style projects do not support `System.Web` web apps. So the web project stays as it is, and I move the shared code into SDK-style libraries that both apps use.

<details>
<summary>Deeper answer</summary>

The usual plan:

1. Move business logic out of controllers into class libraries.
2. Convert those libraries to SDK-style, targeting `netstandard2.0` or `net48;net10.0`.
3. The old MVC 5 web project references them as before.
4. The new ASP.NET Core project references the same libraries.

So most of the code is already shared before you move a single controller. The web project is the thin part that you rewrite.

</details>

**Follow-ups:**
- How do you convert an old-style class library to SDK-style?
- Can an old-style project reference an SDK-style project? (Yes, if the targets are compatible.)

**Avoid saying:** "We changed the MVC 5 project to target net10.0." MVC 5 does not run on modern .NET.

### Q8. Can a .NET Framework project use a library built for .NET 10?

**Say this first:** No. A `net10.0` library uses APIs that .NET Framework does not have. The arrow goes one way: modern apps can use `netstandard2.0` libraries, but old apps cannot use modern-only libraries.

<details>
<summary>Deeper answer</summary>

| App runs on | Can use `netstandard2.0` | Can use `net48` | Can use `net10.0` |
| --- | --- | --- | --- |
| .NET Framework 4.8 | Yes | Yes | No |
| .NET 10 | Yes | Sometimes, with warnings, and only if it uses no Windows-only or missing APIs | Yes |

A .NET 10 app can reference a `net48` library. NuGet gives a warning, and it fails at run time if the library calls an API that is missing. So it is a risky shortcut, not a plan.

</details>

**Follow-ups:**
- What warning do you see when a .NET 10 app uses a `net48` package? (NU1701.)
- How do you fix a package that has only a `net48` version?

**Avoid saying:** "Any .NET library works with any .NET app." Compatibility depends on the targets.

## Mistakes in real projects

1. **Targeting `netstandard2.1` for a shared library.** The .NET Framework app cannot use it. Fix: use `netstandard2.0` or multi-target with `net48`.
2. **Using .NET Standard 2.0 libraries on 4.6.1.** Missing-DLL errors appear in production. Fix: move the app to 4.8 first.
3. **Writing `TargetFramework` instead of `TargetFrameworks`.** The project builds only one target, or fails with an error. Fix: use the plural for more than one target.
4. **Too many `#if` blocks.** The code becomes hard to read. Fix: put each version behind an interface, or in its own file.
5. **Never removing the old target.** The library keeps `net48` years after the old app is gone. Fix: drop the old target once no .NET Framework app uses it.

## Compare with

| | .NET Standard 2.0 | Multi-targeting | Target .NET 10 only |
| --- | --- | --- | --- |
| What it is | An API list many runtimes support | One project, one DLL per target | One DLL for modern .NET |
| Works with .NET Framework | Yes (best on 4.7.2+) | Yes, with a `net48` target | No |
| API set | Common set only | Full set per target | Full modern set |
| Best for | Shared business logic during a migration | Code that needs different APIs per runtime | New code and apps after the migration |

## Where I used this

- Do you have a shared library that both an old and a new app use? What does it target?
- Have you seen a "Could not load file or assembly" error on 4.6.1? What fixed it?
- Did you ever use `#if` for different frameworks? What was the difference in code?
- Which libraries in your solution could move to `netstandard2.0` today?

## Remember this

- .NET Standard is an API list, not a runtime. Use `netstandard2.0` to share code with .NET Framework.
- .NET Standard 2.1 does not run on .NET Framework. No new versions after 2.1.
- Multi-targeting: `<TargetFrameworks>net48;net10.0</TargetFrameworks>` gives one DLL per target.
- Use `#if NETFRAMEWORK` or `#if NET8_0_OR_GREATER` for small differences.
- 4.6.1 handles .NET Standard 2.0 badly. Move to 4.7.2 or 4.8 first.
