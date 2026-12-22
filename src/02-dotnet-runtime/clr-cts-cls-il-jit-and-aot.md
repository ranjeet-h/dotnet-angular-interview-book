# CLR, CTS, CLS, IL, JIT and AOT

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You write C#. Your colleague writes VB.NET. Both of you call the same library, and it works. The same DLL runs on a Windows laptop and on a Linux server in Azure. How?

The answer is a chain of parts: IL, the CLR, the JIT, the CTS and the CLS. Interviewers love the question "What happens when you run a C# program?" because it checks if you know this chain. Newer interviews also ask about AOT, because it makes apps start faster in containers.

## The idea in plain words

Think of a film made in Hindi and shown all over India. The studio does not make a separate film for each state. It makes one master copy. In each state, the cinema adds subtitles in the local language at show time.

- The master copy is **IL**, the in-between code that the C# compiler makes.
- The cinema is the **CLR**, the engine that runs your program.
- Adding subtitles at show time is the **JIT**, which turns IL into machine code while the app runs.
- Printing the subtitles before the film reaches the cinema is **AOT** (ahead-of-time compilation).
- The rule that every film must follow the censor board's standard is the **CTS** and **CLS**: shared rules so all languages fit together.

In one line: C# compiles to IL; the CLR loads the IL; the JIT turns it into machine code just before each method runs.

## How it works

1. **You build.** The C# compiler, called **Roslyn** (`csc`), turns your code into **IL** (Intermediate Language, also called MSIL or CIL). IL is a CPU-neutral set of instructions. The compiler also writes **metadata**, which describes every type, method and field. IL and metadata go into an **assembly**, a `.dll` or `.exe` file.
2. **You start the app.** The **CLR** (Common Language Runtime) starts. In .NET Framework it is `clr.dll`. In modern .NET it is called **CoreCLR**. The CLR loads your assembly and checks it.
3. **A method is called for the first time.** The **JIT compiler** (just-in-time compiler) reads that method's IL. It turns it into native machine code for this CPU, for example x64 or Arm64.
4. **The machine code is kept.** The next call to the same method runs the stored machine code. It is kept in memory only while the process runs. When the app restarts, the JIT works again.
5. **The CLR keeps helping while the app runs.** It manages memory with the garbage collector, checks types, handles exceptions, and manages threads.

```mermaid
flowchart LR
    CS["C# / VB.NET / F# code"] -->|"Roslyn compiler"| IL["Assembly: IL + metadata (.dll)"]
    IL -->|"app starts"| CLR["CLR loads the assembly"]
    CLR -->|"first call to a method"| JIT["JIT turns IL into machine code"]
    JIT --> RUN["CPU runs machine code"]
    IL -.->|"AOT: at publish time"| NATIVE["Machine code ready before start"]
```

Two rule books make many languages work together:

- **CTS (Common Type System)** defines how types work in .NET. It says what a class, struct, interface, enum and delegate are. C# `int`, VB.NET `Integer` and F# `int` all map to the same CTS type, `System.Int32`.
- **CLS (Common Language Specification)** is a smaller set of rules inside the CTS. If your public API follows the CLS, every .NET language can use it. For example, `uint` is in the CTS, but it is not CLS-compliant, because some languages have no unsigned types.

Modern .NET adds two speed-ups to the JIT:

- **Tiered compilation** (on by default since .NET Core 3.0). The JIT first makes quick, less optimized code so the app starts fast. When a method is called many times, the JIT compiles it again with full optimization.
- **Dynamic PGO** (profile-guided optimization, on by default since .NET 8). While the app runs, the JIT notes which paths your code really takes. It uses that to make the hot paths faster.

## Code you would write at work

A tiny method and the IL the compiler makes for it (Release build). You can see IL with ILSpy, dotPeek or `ildasm`:

```csharp
public class Calculator
{
    public int Add(int a, int b) => a + b;
}
```

```text
// IL for Add. Argument 0 is "this", so a and b are arguments 1 and 2.
ldarg.1   // push a onto the stack
ldarg.2   // push b onto the stack
add       // pop both, push a + b
ret       // return the top of the stack
```

Marking a library as CLS-compliant, so the compiler warns about public APIs that other languages may not use:

```csharp
using System;

[assembly: CLSCompliant(true)]

public class Account
{
    public uint Points { get; set; }        // warning CS3003: uint is not CLS-compliant
    public long Balance { get; set; }       // fine: long is CLS-compliant

    [CLSCompliant(false)]                   // you accept this one member is not compliant
    public ulong RawId { get; set; }
}
```

Choosing how your app compiles at publish time (.NET 8 and later, SDK-style project):

```xml
<PropertyGroup>
  <TargetFramework>net10.0</TargetFramework>

  <!-- Option 1: ReadyToRun. Ships IL plus pre-made machine code. Faster start, JIT still there. -->
  <PublishReadyToRun>true</PublishReadyToRun>

  <!-- Option 2: Native AOT. One native file, no JIT at run time. Use one option, not both. -->
  <!-- <PublishAot>true</PublishAot> -->
</PropertyGroup>
```

```bash
# Native AOT and ReadyToRun build for one OS and CPU, so you give a runtime identifier
dotnet publish -c Release -r linux-x64
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 3.5 | CLR 2. JIT at run time. **NGen** (Native Image Generator) can pre-compile assemblies on the machine. | "Framework 2.0 to 3.5 all used CLR 2." |
| .NET Framework 4.0 to 4.8.1 | CLR 4. Since 4.6, the 64-bit JIT is **RyuJIT**. NGen still exists: `ngen install MyApp.exe`. | "Our 4.6.1 app runs on CLR 4 with RyuJIT. We could use NGen for faster start." |
| .NET Core 3.0 and later | CoreCLR. Tiered compilation on by default. **ReadyToRun** replaces NGen for pre-compiling. | "Tiered JIT gives fast start first, then optimized code for hot methods." |
| .NET 7 | **Native AOT** for console apps. | "Native AOT came in .NET 7 for console apps." |
| .NET 8 and later | Dynamic PGO on by default. Native AOT works for ASP.NET Core minimal APIs and gRPC, but not for MVC controllers or Razor. | "We can publish a minimal API as Native AOT for fast start in containers." |

Native AOT support grows in each release. For EF Core and other libraries, check the docs for your version before you plan on AOT.

## Interview questions

### Q1. What happens when you run a C# program, from code to output?

**Say this first:** The C# compiler turns my code into IL and metadata inside an assembly. When the app starts, the CLR loads the assembly. When a method is called the first time, the JIT turns its IL into machine code, and the CPU runs that code.

<details>
<summary>Deeper answer</summary>

1. Roslyn compiles `.cs` files to IL plus metadata. The assembly also has a **manifest**, a list of its name, version and the other assemblies it needs.
2. The host starts the runtime. In .NET Framework, Windows sees the `.exe` is a .NET file and starts the CLR. In modern .NET, a small host (`dotnet` or the app's own `.exe`) starts CoreCLR.
3. The CLR loads the assembly and finds `Main`.
4. Each method is JIT-compiled on its first call. The CLR first checks the IL is type-safe.
5. While running, the CLR gives garbage collection, exception handling and thread management.

</details>

**Follow-ups:**
- Where is the JIT output stored? (In memory, for the life of the process.)
- What is in the metadata?

**Avoid saying:** "C# compiles straight to machine code." By default it compiles to IL. Only AOT makes machine code before the app runs.

### Q2. What is the CLR, and what does it do?

**Say this first:** The CLR is the runtime engine of .NET. It loads assemblies, JIT-compiles IL to machine code, and manages memory with the garbage collector. It also handles exceptions, type safety and threads.

<details>
<summary>Deeper answer</summary>

Main jobs of the CLR:

- **Class loader:** loads types from assemblies when they are first used.
- **JIT compiler:** turns IL into machine code.
- **Garbage collector:** frees objects nobody uses. See [Garbage collection](garbage-collection.md).
- **Type safety:** stops code from treating memory as the wrong type.
- **Exception handling:** one model for all .NET languages.
- **Thread management:** the thread pool, locks and so on.
- **Interop:** calls into native code. See [Managed vs unmanaged code, P/Invoke](managed-vs-unmanaged-code-p-invoke.md).

Code that runs under the CLR is called **managed code**.

</details>

**Follow-ups:**
- What is the difference between the CLR and the BCL? (The BCL, base class library, is the set of classes like `List<T>` and `File`. The CLR is the engine that runs them.)
- Which CLR version does .NET Framework 4.8 use? (CLR 4.)

**Avoid saying:** "The CLR is the compiler." The compiler is Roslyn. The CLR runs the compiled code.

### Q3. What is the difference between CTS and CLS?

**Say this first:** The CTS defines all the types .NET supports and how they behave. The CLS is a smaller set of rules from the CTS that every .NET language must support. If a public API follows the CLS, any .NET language can use it.

<details>
<summary>Deeper answer</summary>

The CTS includes value types and reference types, classes, interfaces, delegates and so on. It maps C# `int` and VB.NET `Integer` to the same `System.Int32`. That is why a C# library works from VB.NET.

The CLS limits what you show in public. Examples of CLS rules:

- Do not use unsigned types like `uint` or `ulong` in public members.
- Do not have two public names that differ only by case, like `Total` and `total`.

Add `[assembly: CLSCompliant(true)]` and the compiler will warn you about breaks.

</details>

**Follow-ups:**
- Is `uint` CLS-compliant? (No.)
- Does CLS matter inside private code? (No. Only public and protected members.)

**Avoid saying:** "CLS and CTS are the same thing." CLS is a subset of CTS.

### Q4. What is IL, and why not compile C# straight to machine code?

**Say this first:** IL is a CPU-neutral instruction set that all .NET languages compile to. One IL file can run on x64, Arm64, Windows or Linux, because the JIT makes the right machine code on each machine. The JIT can also optimize for the exact CPU and for how the app really runs.

<details>
<summary>Deeper answer</summary>

Benefits of IL:

- **Portable:** build once, run on many CPUs and operating systems.
- **Many languages:** C#, VB.NET and F# all produce IL, so they work together.
- **Rich metadata:** reflection, serializers and DI containers read it.
- **Safety:** the CLR can check IL for type safety before it runs.
- **Run-time optimization:** tiered JIT and Dynamic PGO use real usage data.

The cost is a slower first call to each method. ReadyToRun and Native AOT reduce that cost.

</details>

**Follow-ups:**
- How do you see the IL of a method? (ILSpy, dotPeek, `ildasm`, or sharplab.io.)
- Can someone read your source code from IL? (Mostly yes. Obfuscators make it harder.)

**Avoid saying:** "IL is slower because it is interpreted." IL is not interpreted. The JIT compiles it to machine code.

### Q5. What is the JIT? What types of JIT are there?

**Say this first:** The JIT compiles a method from IL to machine code the first time that method is called. Old books list three types: Normal JIT, Econo JIT and Pre-JIT. Today, normal JIT is the default, and Pre-JIT means NGen in .NET Framework or ReadyToRun in modern .NET.

<details>
<summary>Deeper answer</summary>

This is a common question in Indian interviews, so know the old terms:

- **Normal JIT:** compiles each method on first call and keeps the code in memory. This is what runs today.
- **Econo JIT:** compiled methods but did not keep the code, to save memory. It was used in very old and small devices. It is no longer used.
- **Pre-JIT:** compiles the whole assembly before the app runs. In .NET Framework this is **NGen**. In modern .NET it is **ReadyToRun** or **Native AOT**.

Then add the modern part. Since .NET Core 3.0, **tiered compilation** gives quick code first and optimized code later, for methods called often.

</details>

**Follow-ups:**
- What is tiered compilation?
- What is RyuJIT? (The JIT used in .NET Framework 4.6 and later on 64-bit, and in modern .NET.)

**Avoid saying:** "Econo JIT is what .NET uses today." It is a historical term.

### Q6. What is the difference between JIT, ReadyToRun and Native AOT?

**Say this first:** JIT compiles at run time, so startup is slower but code is well optimized. ReadyToRun ships IL plus ready machine code, so startup is faster and the JIT can still improve hot code. Native AOT makes one native file with no JIT at all, so it starts fastest and uses less memory, but it has limits.

<details>
<summary>Deeper answer</summary>

Native AOT limits:

- No loading of new assemblies at run time, and no `Reflection.Emit`.
- Reflection-heavy code may break. The build uses **trimming**, which removes code it thinks is not used. You must fix trim warnings.
- You publish once per OS and CPU, for example `linux-x64` or `win-x64`.
- In ASP.NET Core, minimal APIs and gRPC work; MVC controllers and Razor do not.

Good fits for Native AOT: small APIs in containers, Azure Functions where cold start matters, and command-line tools. Big MVC apps with EF Core usually stay on JIT, maybe with ReadyToRun.

</details>

**Follow-ups:**
- What is trimming?
- Why might a Native AOT app be slower at peak than a JIT app? (The JIT can use Dynamic PGO with real run-time data; AOT cannot.)

**Avoid saying:** "Native AOT is always faster." It starts faster. Long-running throughput can be equal or lower.

### Q7. What is tiered compilation?

**Say this first:** The JIT compiles each method twice when needed. First it makes quick code with few optimizations, so the app starts fast. If the method gets called many times, the JIT compiles it again with full optimization in the background.

<details>
<summary>Deeper answer</summary>

Tier 0 is the quick code. Tier 1 is the optimized code. Methods with loops can switch to optimized code while they run, through a feature called **on-stack replacement**. Dynamic PGO, on by default since .NET 8, collects data in tier 0 and uses it in tier 1. You can turn tiered compilation off with `<TieredCompilation>false</TieredCompilation>`, but it is rarely a good idea. .NET Framework has no tiered compilation.

</details>

**Follow-ups:**
- Why do benchmarks need a warm-up? (So the code reaches tier 1 before you measure.)
- What is BenchmarkDotNet?

**Avoid saying:** "The first call is slow because of the GC." It is slow because of JIT compilation.

## Mistakes in real projects

1. **Measuring speed on the first request.** The first call includes JIT time. Fix: warm up first, or use BenchmarkDotNet for micro-benchmarks.
2. **Turning on Native AOT for an MVC app with heavy reflection.** The build gives many trim warnings and the app fails at run time. Fix: use ReadyToRun, or move only small minimal APIs to AOT.
3. **Ignoring trim warnings.** Code that works in debug fails after publish. Fix: treat trim and AOT warnings as errors in the pipeline.
4. **Public `uint` and `ulong` in a shared library used by VB.NET teams.** Fix: use `int` or `long` in public APIs, or mark the assembly `CLSCompliant` and fix the warnings.
5. **Slow cold start on Azure App Service after each deploy.** Fix: use deployment slots with warm-up, or ReadyToRun to cut JIT time.

## Compare with

| | JIT (default) | ReadyToRun | Native AOT |
| --- | --- | --- | --- |
| When code becomes machine code | At run time, per method | Mostly at publish; JIT still used | Fully at publish |
| Startup | Slowest | Faster | Fastest |
| File size | Small | Bigger (IL + native) | One native file, trimmed |
| Reflection and dynamic loading | Full | Full | Limited |
| Old .NET Framework version of this | Normal JIT | NGen | None |

## Where I used this

- Have you ever seen slow first requests after a deploy? What did you do about it?
- Did you use ILSpy or a decompiler to debug a third-party DLL? What did you find?
- Has your team shared code between C# and VB.NET projects?
- Would Native AOT suit any service in your project? Why or why not?

## Remember this

- C# → IL + metadata (assembly) → CLR loads it → JIT makes machine code on first call.
- CTS = all .NET types. CLS = the subset every language must support (no public `uint`).
- JIT output lives in memory only; it is lost when the process stops.
- Pre-JIT: NGen in .NET Framework; ReadyToRun or Native AOT in modern .NET.
- Native AOT: fastest start, no JIT, limited reflection; fits small APIs and tools.
