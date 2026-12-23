# NuGet, .csproj styles and MSBuild

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Two developers add a new file to the same project on the same day. Both change the `.csproj`, because the old format lists every file. Now there is a merge conflict in a 900-line XML file. Later, the build server fails with "package not found", because the `packages` folder was not restored.

These problems come from the old project format and the old way of storing NuGet packages. Modern .NET uses short SDK-style project files and `PackageReference`. Interviewers ask about this to see if you can run a clean build, fix package problems, and move an old project forward.

## The idea in plain words

Think of ordering groceries for a big family function. The old way: you write every single item on a long list, even the salt inside the masala packet. Each family member keeps their own full copy of the items at home. The new way: you write only what you want, like "biryani for 50". The caterer knows what goes inside, and one central store keeps the stock.

- The order list is the **project file** (`.csproj`).
- The old long list is the **old-style .csproj** with **packages.config**.
- The short order is the **SDK-style .csproj** with **PackageReference**.
- The caterer who turns the order into food is **MSBuild**, the build engine.
- The grocery store is **NuGet**, the package manager, and its central stock is the global packages folder.

**NuGet** is the package manager for .NET. A **package** (`.nupkg`) is a zip file with DLLs and a description. **MSBuild** is the engine that reads your `.csproj` and builds the app.

## How it works

1. **You add a package.** In Visual Studio, or with `dotnet add package Serilog`. With `PackageReference`, one line goes into the `.csproj`.
2. **Restore.** NuGet reads the project file. It downloads each package and the packages they depend on, called **transitive dependencies**. It stores them in the global packages folder, `%userprofile%\.nuget\packages`.
3. **Build.** MSBuild reads the project file. A project file has four kinds of parts:
   - **Properties** are single values, like `TargetFramework` or `Configuration`.
   - **Items** are lists of things, like source files and package references.
   - **Tasks** are small actions, like "compile" or "copy files".
   - **Targets** are named groups of tasks, like `Build`, `Clean` or `Publish`.
4. **Output.** The C# compiler runs. MSBuild copies the DLLs from packages to `bin`, and writes the app.

```mermaid
flowchart LR
    A[".csproj: properties + items"] --> B["Restore: NuGet downloads packages"]
    B --> C["Global packages folder"]
    A --> D["MSBuild runs targets: Build"]
    C --> D
    D --> E["csc compiles C#"]
    E --> F["bin folder: your DLL + package DLLs"]
```

There are two styles of project file, and two ways to list packages:

| | Old style | New style |
| --- | --- | --- |
| Project file | Old-style `.csproj`, lists every file | SDK-style `.csproj`, includes all `.cs` files on its own |
| Package list | `packages.config` file | `PackageReference` lines inside the `.csproj` |
| Where packages live | A `packages` folder next to the solution | The global packages folder per user |
| Transitive packages | Every one is listed by hand | Found during restore |

## Code you would write at work

An **old-style** `.csproj`, like a .NET Framework 4.6.1 MVC 5 project (cut down; real ones are hundreds of lines):

```xml
<Project ToolsVersion="15.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <PropertyGroup>
    <TargetFrameworkVersion>v4.6.1</TargetFrameworkVersion>
    <OutputType>Library</OutputType>
  </PropertyGroup>
  <ItemGroup>
    <!-- Every package DLL has a path into the solution's packages folder -->
    <Reference Include="Newtonsoft.Json">
      <HintPath>..\packages\Newtonsoft.Json.13.0.3\lib\net45\Newtonsoft.Json.dll</HintPath>
    </Reference>
  </ItemGroup>
  <ItemGroup>
    <!-- Every source file is listed, so adding a file changes this file -->
    <Compile Include="Controllers\HomeController.cs" />
    <Compile Include="Models\Order.cs" />
  </ItemGroup>
  <Import Project="$(MSBuildToolsPath)\Microsoft.CSharp.targets" />
</Project>
```

The matching `packages.config`:

```xml
<packages>
  <package id="Newtonsoft.Json" version="13.0.3" targetFramework="net461" />
</packages>
```

An **SDK-style** `.csproj` doing the same job. This style also works for .NET Framework class libraries:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>   <!-- or net48 for a Framework library -->
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Newtonsoft.Json" Version="13.0.3" />
  </ItemGroup>
  <!-- No file list: all .cs files under this folder are included -->
</Project>
```

**Central Package Management** keeps one version of each package for the whole solution. Put this file at the solution root (NuGet 6.2 and later):

```xml
<!-- Directory.Packages.props -->
<Project>
  <PropertyGroup>
    <ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>
  </PropertyGroup>
  <ItemGroup>
    <PackageVersion Include="Newtonsoft.Json" Version="13.0.3" />
    <PackageVersion Include="Serilog" Version="4.0.0" />
  </ItemGroup>
</Project>
```

Each project then writes `<PackageReference Include="Newtonsoft.Json" />` with no version.

A `nuget.config` that adds your company's Azure Artifacts feed:

```xml
<configuration>
  <packageSources>
    <clear />  <!-- only the sources below, so builds are repeatable -->
    <add key="nuget.org" value="https://api.nuget.org/v3/index.json" />
    <add key="company" value="https://pkgs.dev.azure.com/MyOrg/_packaging/MyFeed/nuget/v3/index.json" />
  </packageSources>
</configuration>
```

An Azure DevOps pipeline for an old-style .NET Framework web app. It needs a Windows agent and Visual Studio's MSBuild:

```yaml
pool:
  vmImage: 'windows-latest'
steps:
- task: NuGetToolInstaller@1
- task: NuGetAuthenticate@1          # lets restore read the private Azure Artifacts feed
- task: NuGetCommand@2
  inputs:
    restoreSolution: '**/*.sln'      # packages.config projects need "nuget restore"
- task: VSBuild@1
  inputs:
    solution: '**/*.sln'
    configuration: 'Release'
    msbuildArgs: '/p:DeployOnBuild=true /p:WebPublishMethod=Package /p:PackageLocation="$(Build.ArtifactStagingDirectory)"'
```

For SDK-style projects, the steps are shorter: `NuGetAuthenticate@1`, then `dotnet restore`, `dotnet build` and `dotnet test`.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework, VS 2015 and before | Old-style `.csproj` and `packages.config` only. Build with `msbuild.exe`. | "Our old projects list every file and use packages.config." |
| VS 2017 and later | SDK-style projects and `PackageReference` arrive. Visual Studio can migrate `packages.config` to `PackageReference` with a right-click. The migrate option does not support classic ASP.NET web projects. | "We moved our class libraries to PackageReference. The MVC 5 web project still uses packages.config." |
| .NET Core 1.0 and later | SDK-style only. `dotnet` CLI: `restore`, `build`, `test`, `pack`, `publish`. `dotnet build` runs MSBuild inside. | "dotnet build is MSBuild under the hood." |
| NuGet 6.2 (VS 2022) and later | Central Package Management with `Directory.Packages.props`. | "One file controls package versions for all projects." |
| .NET 8 SDK and later | NuGet audit warns about packages with known security holes during restore. | "Restore warns us about vulnerable packages. We can make the pipeline fail on them." |

Classic ASP.NET web projects (MVC 5, Web API 2, WebForms) do not officially support the SDK style. Keep them in the old style until you move them to ASP.NET Core.

## Interview questions

### Q1. What is NuGet, and what is inside a package?

**Say this first:** NuGet is the package manager for .NET. A package is a `.nupkg` file, which is a zip with DLLs for each target framework and a `.nuspec` file that describes it. Packages come from nuget.org or a private feed like Azure Artifacts.

<details>
<summary>Deeper answer</summary>

Inside a `.nupkg`:

- `lib/<framework>/` folders, like `lib/net48/` and `lib/net8.0/`, with the DLLs for each.
- A `.nuspec` file: id, version, authors and the list of dependencies.
- Optional: `build/` folders with MSBuild files, analyzers, native DLLs under `runtimes/`.

NuGet picks the folder that best matches your project's target framework. You create a package with `dotnet pack`, and publish it with `dotnet nuget push`.

</details>

**Follow-ups:**
- How does NuGet choose between `lib/netstandard2.0` and `lib/net8.0`? (It picks the nearest compatible framework.)
- How do you publish a package to Azure Artifacts?

**Avoid saying:** "NuGet is only for Microsoft libraries." Anyone can publish, and companies host their own feeds.

### Q2. What is the difference between packages.config and PackageReference?

**Say this first:** `packages.config` is a separate file that lists every package, including transitive ones, and keeps copies in a solution `packages` folder. `PackageReference` puts only direct packages in the `.csproj`. NuGet finds the transitive ones and uses a global cache, so it is cleaner and restores faster.

<details>
<summary>Deeper answer</summary>

| | packages.config | PackageReference |
| --- | --- | --- |
| Lists | All packages, direct and transitive | Only direct packages |
| Storage | `packages` folder per solution | Global folder per user |
| DLL paths | `HintPath` in `.csproj` | Added by MSBuild at build time |
| Lock file | No | Optional, `packages.lock.json` |
| `install.ps1` and `web.config` transforms | Supported | Not supported |

The last row matters. Some old packages change `web.config` when installed. Those features do not run with `PackageReference`. Check this before you migrate.

</details>

**Follow-ups:**
- How do you migrate? (Right-click `packages.config` in Visual Studio and choose to migrate it to PackageReference.)
- What is a transitive dependency?

**Avoid saying:** "They are the same, just in a different file." Restore, storage and transitive handling differ.

### Q3. What is the difference between an old-style and an SDK-style .csproj?

**Say this first:** The old style lists every source file and every DLL path, so it is long and causes merge conflicts. The SDK style starts with `<Project Sdk="Microsoft.NET.Sdk">`, includes all files in the folder by default, and uses `PackageReference`. It is short, easy to read, and supports multi-targeting.

<details>
<summary>Deeper answer</summary>

Other SDK-style features:

- **Multi-targeting:** `<TargetFrameworks>net48;net10.0</TargetFrameworks>` builds one DLL per framework.
- **Different SDKs:** `Microsoft.NET.Sdk.Web` for ASP.NET Core, `Microsoft.NET.Sdk.Worker` for background services.
- **Package settings in the project:** `PackageId`, `Version` and `Description` go in the `.csproj`, so `dotnet pack` needs no `.nuspec`.
- **Edit without unloading:** in Visual Studio you can open and edit the file while the project stays loaded.

SDK style can target .NET Framework too. It works well for class libraries and console apps. Classic ASP.NET web projects are the main exception.

</details>

**Follow-ups:**
- How do you exclude a file in SDK style? (`<Compile Remove="Old\**" />`.)
- What is `Directory.Build.props`?

**Avoid saying:** "SDK-style projects only work for .NET Core." They also work for .NET Framework libraries.

### Q4. What is MSBuild? What are properties, items, targets and tasks?

**Say this first:** MSBuild is the build engine of .NET. The `.csproj` is an MSBuild file. Properties are single values. Items are lists, like files and packages. Tasks are actions, like compile or copy. Targets are named steps that run tasks.

<details>
<summary>Deeper answer</summary>

Example: a target that copies a config file after build:

```xml
<Target Name="CopyLocalSettings" AfterTargets="Build">
  <Copy SourceFiles="settings.local.json" DestinationFolder="$(OutDir)" />
</Target>
```

Here `$(OutDir)` is a property, `Copy` is a task, and `CopyLocalSettings` is a target. Useful commands:

- `msbuild MySolution.sln /p:Configuration=Release /m` builds in parallel.
- `dotnet build -bl` writes a **binary log**. You open it in the MSBuild Structured Log Viewer to see why a build failed.

</details>

**Follow-ups:**
- What is the difference between `dotnet build` and `msbuild`? (`dotnet build` runs MSBuild from the .NET SDK. `msbuild.exe` comes with Visual Studio and is needed for old web projects.)
- How do you pass a property from the command line? (`-p:Name=Value`.)

**Avoid saying:** "MSBuild is part of Visual Studio only." It ships with the .NET SDK too and runs on Linux.

### Q5. What are Directory.Build.props and Central Package Management?

**Say this first:** `Directory.Build.props` is a file MSBuild imports into every project below its folder. You put shared settings there, like `LangVersion` or `Nullable`. Central Package Management uses `Directory.Packages.props` to set every package version in one place, so all projects use the same version.

<details>
<summary>Deeper answer</summary>

```xml
<!-- Directory.Build.props at the solution root -->
<Project>
  <PropertyGroup>
    <Nullable>enable</Nullable>
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
  </PropertyGroup>
</Project>
```

With Central Package Management, a project writes `<PackageReference Include="Serilog" />` and the version comes from `Directory.Packages.props`. This stops the "two versions of one package" problem that causes load errors in .NET Framework apps.

</details>

**Follow-ups:**
- What is `Directory.Build.targets` for? (Shared targets that run after the project's own settings.)
- Can one project override a central version? (Yes, with `VersionOverride`.)

**Avoid saying:** "We copy the same settings into every .csproj." It drifts over time.

### Q6. How do you use private NuGet packages in an Azure DevOps pipeline?

**Say this first:** We publish internal packages to an Azure Artifacts feed. The repo has a `nuget.config` that lists the feed. In the pipeline, the `NuGetAuthenticate@1` task signs in to the feed before restore, so no password goes into the repo.

<details>
<summary>Deeper answer</summary>

Steps:

1. Create a feed in Azure Artifacts. Give the build service permission to read it, or to push to it.
2. Add the feed URL to `nuget.config`.
3. In the pipeline, run `NuGetAuthenticate@1`, then `dotnet restore` or `NuGetCommand@2` for `packages.config` projects.
4. To publish a library: `dotnet pack`, then `dotnet nuget push` with the feed, or the `NuGetCommand@2` push command.

On a developer machine, Visual Studio signs in with your Azure DevOps account. With the CLI, you install the Azure Artifacts credential provider.

</details>

**Follow-ups:**
- What is an upstream source in Azure Artifacts? (The feed also caches packages from nuget.org.)
- How do you version internal packages?

**Avoid saying:** "We put the feed's personal access token in nuget.config in Git." Secrets must never be in the repo.

### Q7. How do you handle package version conflicts and repeatable builds?

**Say this first:** I keep one version of each package across the solution, ideally with Central Package Management. I treat warnings like `NU1605`, package downgrade, as errors. For repeatable builds, I turn on a lock file and restore with `--locked-mode` in the pipeline.

<details>
<summary>Deeper answer</summary>

- `<RestorePackagesWithLockFile>true</RestorePackagesWithLockFile>` writes `packages.lock.json` with exact versions of every package, including transitive ones.
- `dotnet restore --locked-mode` fails if the lock file and project do not match. So the build uses exactly what was tested.
- `dotnet list package --outdated` and `dotnet list package --vulnerable` show packages to update.
- Avoid floating versions like `6.*` in production apps.

In .NET Framework with `packages.config`, use "Consolidate" in the NuGet manager, and keep binding redirects in sync.

</details>

**Follow-ups:**
- What is a diamond dependency? (Two packages need different versions of the same third package.)
- How does NuGet pick a version when two packages need different ones? (It uses the lowest version that meets every range. A version you reference directly wins over a transitive one. Check the NuGet docs for the full rules.)

**Avoid saying:** "We update all packages to the latest every week without tests." Updates must go through tests like any other change.

## Mistakes in real projects

1. **Committing the `packages` folder to Git.** The repo becomes huge. Fix: ignore it and restore in the pipeline.
2. **Different versions of one package in different projects.** One project wins at build, another fails at run time. Fix: consolidate, or use Central Package Management.
3. **Migrating a project with packages that use `install.ps1` or `web.config` transforms.** Settings silently stop being added. Fix: check each package before you move it to `PackageReference`, and move needed settings by hand.
4. **Putting feed passwords in `nuget.config`.** Fix: use `NuGetAuthenticate@1` in pipelines and the credential provider on dev machines.
5. **Using `dotnet build` for a classic MVC 5 web project.** It cannot find the web targets that come with Visual Studio. Fix: use `msbuild` from Visual Studio, or the `VSBuild@1` task.

## Compare with

| | `dotnet` CLI | `msbuild.exe` (Visual Studio) |
| --- | --- | --- |
| Comes with | .NET SDK | Visual Studio or Build Tools for Visual Studio |
| Runs on | Windows, Linux, macOS | Windows |
| Builds | SDK-style projects, including those that target .NET Framework | All projects, including old-style web projects |
| Typical Azure DevOps task | `DotNetCoreCLI@2` or a `script` step | `VSBuild@1` or `MSBuild@1` |
| Restore | `dotnet restore` (PackageReference) | `nuget restore` or `msbuild -t:restore` |

## Where I used this

- Does your current project use `packages.config` or `PackageReference`? Have you migrated any project?
- Have you published an internal NuGet package to Azure Artifacts? What was in it?
- Did you ever fix a build that worked locally but failed in Azure DevOps? What was the cause?
- Have you added a custom MSBuild target or a `Directory.Build.props` file? What problem did it solve?

## Remember this

- NuGet package = `.nupkg` zip with `lib/<framework>/` DLLs and a `.nuspec`.
- `packages.config` lists everything and uses a solution `packages` folder; `PackageReference` lists direct packages only.
- Old `.csproj` lists every file; SDK-style starts with `<Project Sdk="...">` and includes files on its own.
- MSBuild: properties (values), items (lists), tasks (actions), targets (steps).
- Private feeds: Azure Artifacts + `nuget.config` + `NuGetAuthenticate@1`; never commit tokens.
