# Assemblies, manifest, strong names, GAC and versioning

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You deploy a small fix to your .NET Framework web app. The site fails with: "Could not load file or assembly 'Newtonsoft.Json, Version=6.0.0.0' or one of its dependencies." It worked on your machine. Now production is down.

This error comes from how .NET finds, names and checks its DLLs. Before .NET, Windows apps had **DLL Hell**: one app installed a new version of a shared DLL and broke another app. .NET added assemblies, version numbers and strong names to fix that. You need to know these parts to fix load errors quickly and to answer a very common interview question.

## The idea in plain words

Think of a sealed courier parcel. The box holds the goods. On the outside is a label: the sender, the product name, the version, and a list of other parcels it needs. A seal shows nobody changed the box after it left the factory.

- The parcel is an **assembly**, a `.dll` or `.exe` file.
- The goods inside are the **IL code** and **resources**, like images and strings.
- The label is the **manifest**, a list of facts about the assembly.
- The seal is the **strong name**, a digital signature with a public key.
- A shared warehouse where many shops pick up the same sealed parcel is the **GAC** (Global Assembly Cache).

In one line: an assembly is the unit that .NET deploys, versions and loads. Its manifest tells the runtime who it is and what it needs.

## How it works

1. **The compiler builds an assembly.** It holds four things: the manifest, type metadata, IL code and resources.
2. **The manifest describes it.** It has the assembly's name, version, culture and public key token. It also lists every other assembly it references, with their versions.
3. **The app asks for an assembly by name.** For example: `Newtonsoft.Json, Version=13.0.0.0, Culture=neutral, PublicKeyToken=30ad4fe6b2a6aeed`. This full name is the assembly's identity.
4. **The runtime finds it.** In .NET Framework, the runtime looks in the GAC first for strong-named assemblies. Then it **probes**, which means it searches the app's folder and its `bin` folder.
5. **The runtime checks the version.** In .NET Framework, a strong-named reference needs the exact version. If only a different version exists, it fails, unless config has a **binding redirect**. A binding redirect is a config rule that says "when anyone asks for version X, give version Y".
6. **Modern .NET is simpler.** It has no GAC. A file called `MyApp.deps.json` lists the exact files the app uses. The runtime accepts the version in that list if it is the same or higher.

```mermaid
flowchart TD
    A["App needs Newtonsoft.Json 6.0.0.0"] --> B{"Binding redirect in web.config?"}
    B -->|"yes"| C["Ask for the new version instead, for example 13.0.0.0"]
    B -->|"no"| D["Ask for 6.0.0.0 exactly"]
    C --> E{"In the GAC?"}
    D --> E
    E -->|"yes"| F["Load from the GAC"]
    E -->|"no"| G["Probe the app folder and bin"]
    G -->|"right version found"| H["Load it"]
    G -->|"wrong or missing"| I["FileLoadException or FileNotFoundException"]
```

There are three version numbers. Each has its own job:

| Attribute | Who uses it | Example |
| --- | --- | --- |
| `AssemblyVersion` | The runtime, when it binds strong-named references | `2.0.0.0` |
| `AssemblyFileVersion` | Windows. You see it in file Properties. | `2.0.5.1234` |
| `AssemblyInformationalVersion` | People. It is the product version, and it can hold text. | `2.0.5+a1b2c3d` |

## Code you would write at work

Version attributes in a classic .NET Framework project, in `Properties/AssemblyInfo.cs`:

```csharp
using System.Reflection;

// Change only for breaking changes. Strong-named callers bind to this exact number.
[assembly: AssemblyVersion("2.0.0.0")]
// Change on every build, so support can tell builds apart.
[assembly: AssemblyFileVersion("2.0.5.1234")]
// Free text for people: version plus the Git commit.
[assembly: AssemblyInformationalVersion("2.0.5+a1b2c3d")]
```

The same in an SDK-style project, set from the Azure DevOps pipeline:

```xml
<PropertyGroup>
  <AssemblyVersion>2.0.0.0</AssemblyVersion>
  <FileVersion>2.0.5.0</FileVersion>
  <!-- Pipeline can pass: dotnet build -p:InformationalVersion=2.0.5+$(Build.SourceVersion) -->
</PropertyGroup>
```

Each of the four parts of `AssemblyVersion` and `FileVersion` must be a number under 65535. So do not pass a date like `20261222` as a part.

A binding redirect in `web.config` for .NET Framework. It sends all old versions to the one in `bin`:

```xml
<runtime>
  <assemblyBinding xmlns="urn:schemas-microsoft-com:asm.v1">
    <dependentAssembly>
      <assemblyIdentity name="Newtonsoft.Json" publicKeyToken="30ad4fe6b2a6aeed" culture="neutral" />
      <bindingRedirect oldVersion="0.0.0.0-13.0.0.0" newVersion="13.0.0.0" />
    </dependentAssembly>
  </assemblyBinding>
</runtime>
```

Reading the identity and versions at run time, for example on a health or "about" endpoint:

```csharp
using System.Diagnostics;
using System.Reflection;

Assembly asm = typeof(Program).Assembly;
Console.WriteLine(asm.FullName);           // MyApi, Version=2.0.0.0, Culture=neutral, PublicKeyToken=null
Console.WriteLine(asm.GetName().Version);  // 2.0.0.0 (AssemblyVersion)

string product = asm.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion;
string file = FileVersionInfo.GetVersionInfo(asm.Location).FileVersion;
```

Signing an assembly with a strong name (SDK-style project). You make the key once with `sn -k MyCompany.snk`:

```xml
<PropertyGroup>
  <SignAssembly>true</SignAssembly>
  <AssemblyOriginatorKeyFile>MyCompany.snk</AssemblyOriginatorKeyFile>
</PropertyGroup>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.x to 3.5 | GAC at `C:\Windows\assembly`. Strong names needed for the GAC. Exact version binding for strong-named references. | "Strong names and the GAC let two versions of one DLL live side by side." |
| .NET Framework 4.0 to 4.8.1 | A separate GAC at `C:\Windows\Microsoft.NET\assembly`. Binding redirects in `app.config` or `web.config`. `AutoGenerateBindingRedirects` can add them for you at build time. Fusion Log Viewer (`fuslogvw.exe`) shows why a load failed. | "On our 4.6.1 app, NuGet updates often need a binding redirect. I check the Fusion log when a load fails." |
| .NET Core 1.0 and later | No GAC. No binding redirects. `deps.json` lists dependencies. The runtime does not check strong-name signatures. Multi-file assemblies are not supported. | "In .NET Core, each app carries its own DLLs, so DLL Hell and binding redirects are gone." |
| .NET 5 to .NET 11 | Same as .NET Core. Strong naming only matters if .NET Framework apps still use your library. | "We sign shared libraries only because old Framework apps still reference them." |

## Interview questions

### Q1. What is an assembly, and what is inside it?

**Say this first:** An assembly is the compiled unit of .NET, a `.dll` or `.exe`. It holds the manifest, type metadata, IL code and resources. It is the unit of deployment, versioning and loading.

<details>
<summary>Deeper answer</summary>

- **Manifest:** identity (name, version, culture, public key token) and the list of referenced assemblies.
- **Type metadata:** every class, method, property and field. Reflection reads it.
- **IL code:** the compiled methods that the JIT turns into machine code.
- **Resources:** embedded files, images and string tables.

An `.exe` assembly has an entry point (`Main`). A `.dll` does not. You can look inside with ILSpy, dotPeek or `ildasm`.

</details>

**Follow-ups:**
- What is a satellite assembly? (An assembly with only resources for one culture, like `hi-IN\MyApp.resources.dll`, for translations.)
- What is the difference between an assembly and a namespace? (A namespace is a logical name group. One assembly can hold many namespaces, and one namespace can span many assemblies.)

**Avoid saying:** "An assembly is the same as a namespace." They are separate ideas.

### Q2. What is the manifest?

**Say this first:** The manifest is the part of an assembly that describes the assembly itself. It holds its name, version, culture and public key token. It also lists every assembly it depends on and the version it was built against.

<details>
<summary>Deeper answer</summary>

The runtime reads the manifest to decide what else to load. Say your app's manifest needs `Newtonsoft.Json` version `6.0.0.0`. The .NET Framework runtime then looks for exactly that version, unless a binding redirect says otherwise. In ILSpy or `ildasm` you can open the manifest and see each `.assembly extern` line, which is one referenced assembly.

</details>

**Follow-ups:**
- What is the difference between the manifest and metadata? (The manifest describes the assembly. Metadata describes the types inside it.)
- Where can you see the manifest?

**Avoid saying:** "The manifest is the .csproj file." The `.csproj` is a build file. The manifest is inside the compiled DLL.

### Q3. What is a strong name? Is it a security feature?

**Say this first:** A strong name is the assembly's name, version and culture, plus a public key and a digital signature. It makes the identity unique, so two companies' `Utils.dll` are different. It is not a security feature. Microsoft says not to rely on it for trust.

<details>
<summary>Deeper answer</summary>

You create a key pair with `sn -k key.snk` and sign at build time. The **public key token** is a short hash of the public key, like `30ad4fe6b2a6aeed` for Newtonsoft.Json.

Why it is not security: the private key for open source libraries is often public, and the runtime can skip the check. For trust, use **Authenticode** code signing, which proves who published the file.

Uses of strong names:

- Needed to put an assembly in the GAC.
- In .NET Framework, a strong-named assembly can only reference other strong-named assemblies.
- Lets two versions of the same DLL load side by side.

In .NET Core and later, the runtime does not check strong-name signatures at all.

</details>

**Follow-ups:**
- What is a public key token?
- What is delay signing? (Signing with only the public key during development, and fully signing later with the private key.)

**Avoid saying:** "Strong naming stops hackers from changing my DLL." It does not give real protection.

### Q4. What is the GAC? Does .NET Core have one?

**Say this first:** The GAC, or Global Assembly Cache, is a machine-wide folder for shared strong-named assemblies in .NET Framework. Many apps can use one copy, and several versions can sit side by side. .NET Core and later have no GAC. Each app carries its own DLLs.

<details>
<summary>Deeper answer</summary>

- For .NET Framework 4.x, the GAC is at `C:\Windows\Microsoft.NET\assembly`. For 2.0 to 3.5 it was `C:\Windows\assembly`.
- Only strong-named assemblies can go in.
- Developers use `gacutil -i MyLib.dll` on their own machines. In production, an installer (MSI) adds them.
- The .NET Framework itself lives there, like `System.Web.dll`.
- The GAC wins over the `bin` folder for the same identity. That can surprise you when a fix in `bin` seems to do nothing.

The modern way is NuGet packages, copied next to each app. There is also a shared framework folder for `Microsoft.NETCore.App`, but it is not a GAC for your own DLLs.

</details>

**Follow-ups:**
- When would you install your own DLL in the GAC? (Rarely. Mostly for COM components, SharePoint or BizTalk.)
- Why did .NET Core drop the GAC?

**Avoid saying:** "Every DLL goes in the GAC." Most apps keep their DLLs private, in `bin`.

### Q5. What is the difference between AssemblyVersion, FileVersion and InformationalVersion?

**Say this first:** `AssemblyVersion` is what the runtime uses to bind references. `FileVersion` is the Windows file version you see in Properties. `InformationalVersion` is the product version for people, and it can hold text like a commit id.

<details>
<summary>Deeper answer</summary>

A good rule for libraries: change `AssemblyVersion` only for major, breaking releases. If it changes on every build, every strong-named caller in .NET Framework needs a new binding redirect. Change `FileVersion` on every build, so support can tell builds apart. Put the full release version and Git commit in `InformationalVersion`.

All three use the format `major.minor.build.revision`, except `InformationalVersion`, which is free text. In SDK-style projects, setting `<Version>` sets the others if you do not set them yourself.

</details>

**Follow-ups:**
- What is semantic versioning? (major.minor.patch: major for breaking changes, minor for new features, patch for fixes.)
- How do you stamp the version in an Azure DevOps pipeline?

**Avoid saying:** "They are the same; set all three to the build number." It causes binding problems for strong-named libraries.

### Q6. How do you fix "Could not load file or assembly ... manifest definition does not match"?

**Say this first:** It means the app asked for one version of a DLL but found another. In .NET Framework, I add or fix a binding redirect in `web.config` so all old versions point to the version in `bin`. Then I check that only one version of that DLL is deployed.

<details>
<summary>Deeper answer</summary>

Steps:

1. Read the full error. It names the assembly and the version it wanted. The code `0x80131040` means a version mismatch.
2. Check which version is in `bin`, and in the GAC.
3. Add a binding redirect, or turn on `<AutoGenerateBindingRedirects>true</AutoGenerateBindingRedirects>`. In the Package Manager Console, `Add-BindingRedirect` can add them too.
4. If it still fails, turn on the **Fusion log** with `fuslogvw.exe`. It shows every folder the runtime searched and why it rejected each file.
5. Make sure all projects in the solution use the same package version. Consolidate in the NuGet manager.

In .NET Core and later, this error is rare. When it happens, check for a stale `deps.json` or DLLs copied by hand.

</details>

**Follow-ups:**
- What is probing?
- Why do web apps not get automatic binding redirects in the same way as exe projects? (Visual Studio shows a warning, and you click it to add them to `web.config`.)

**Avoid saying:** "I copy the DLL from my machine to the server." It hides the version mismatch.

### Q7. What is DLL Hell, and how did .NET solve it?

**Say this first:** DLL Hell was when one app installed a new version of a shared DLL, and other apps broke. .NET solved it in three ways. Each assembly carries its own version. Each app keeps private DLLs in its own folder. Strong names and the GAC let two versions live side by side.

<details>
<summary>Deeper answer</summary>

Before .NET, COM DLLs were registered by name in the Windows registry. Only one version could be registered at a time. .NET added:

- **Private assemblies:** each app keeps its own copy in `bin`. No sharing, no conflict.
- **Version in the identity:** a reference names the exact version it needs.
- **Side by side in the GAC:** `MyLib 1.0` and `MyLib 2.0` can both be installed.
- **Binding redirects:** a controlled way to move to a new version.

Modern .NET goes further. Each app ships its own dependencies, and even its own runtime if you choose.

</details>

**Follow-ups:**
- Can DLL Hell still happen in .NET? (Yes, in a different form: version conflicts between NuGet packages.)
- What is a diamond dependency?

**Avoid saying:** ".NET has no versioning problems." Package version conflicts still happen.

### Q8. What is the difference between Assembly.Load, LoadFrom and LoadFile?

**Say this first:** `Load` takes an assembly name and uses the normal search rules. `LoadFrom` takes a path and can find that file's dependencies in the same folder. `LoadFile` takes a path and loads only that exact file, without resolving its dependencies.

<details>
<summary>Deeper answer</summary>

In .NET Framework, each method loads into a different **load context**, which is a separate list of loaded assemblies. Mixing them can give strange errors like "cannot cast `MyType` to `MyType`", because the same type was loaded twice. `LoadFile` can load the same assembly twice from two paths. That is useful for comparing two versions, but risky.

In modern .NET, `AssemblyLoadContext` replaces these contexts. See [App domains vs AssemblyLoadContext](app-domains-vs-assemblyloadcontext.md).

</details>

**Follow-ups:**
- When would you load an assembly at run time? (Plugins, or modules chosen by configuration.)
- What does the `AssemblyResolve` event do? (It lets your code find an assembly the runtime could not find.)

**Avoid saying:** "They are the same; LoadFile is the newer name." They behave differently.

## Mistakes in real projects

1. **Changing `AssemblyVersion` on every build of a shared library.** Every .NET Framework app that uses it needs new binding redirects. Fix: change `AssemblyVersion` only for breaking releases; change `FileVersion` per build.
2. **Different projects in one solution using different versions of one package.** The build copies one, and another project fails at run time. Fix: consolidate versions, or use Central Package Management.
3. **An old DLL in the GAC that overrides the fixed one in `bin`.** Fix: check the GAC with `gacutil -l` and remove the old one with the installer or `gacutil -u`.
4. **Thinking a strong name protects the code.** Fix: use Authenticode signing for publisher trust, and keep secrets out of DLLs.
5. **Deleting binding redirects to "clean up" `web.config`.** Production fails on the next start. Fix: let `AutoGenerateBindingRedirects` manage them, and review diffs to `web.config` in pull requests.

## Compare with

| | .NET Framework 4.x | .NET Core / .NET 5 and later |
| --- | --- | --- |
| Shared store | GAC | None; each app has its own DLLs |
| How dependencies are found | GAC, then probing the app folder | `deps.json` and the app folder |
| Version mismatch | Fails unless there is a binding redirect | Same or higher version is accepted |
| Strong-name signature | Used for identity and the GAC | Not checked by the runtime |
| Load error tool | Fusion Log Viewer (`fuslogvw.exe`) | `deps.json`, tracing with `COREHOST_TRACE` |

## Where I used this

- When did you last see "Could not load file or assembly"? Which DLL was it, and how did you fix it?
- Does your company sign its own libraries with a strong name? Why?
- How does your Azure DevOps pipeline set version numbers on your DLLs?
- Have you ever had two projects in one solution fighting over a package version?

## Remember this

- Assembly = manifest + metadata + IL + resources, in a `.dll` or `.exe`.
- Strong name = name + version + culture + public key; identity, not security.
- GAC is for shared strong-named DLLs in .NET Framework only; .NET Core has none.
- `AssemblyVersion` for binding, `FileVersion` per build, `InformationalVersion` for people.
- Version mismatch in .NET Framework → binding redirect; check the Fusion log.
