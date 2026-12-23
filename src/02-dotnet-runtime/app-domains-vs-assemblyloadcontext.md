# App domains vs AssemblyLoadContext

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your .NET Framework web app loses every logged-in user's session in the middle of the day. Nobody restarted the server. Someone had only edited `web.config` to change one setting. The cause is the **AppDomain**: ASP.NET restarted it, and the in-memory sessions went with it.

Another team wants a plugin system. Each customer gets its own DLL, and they want to load and unload plugins without stopping the app. In .NET Framework they used AppDomains for this. In .NET Core and later, AppDomains are gone, and **AssemblyLoadContext** does part of the job. Interviewers ask about both, to check your old and new knowledge.

## The idea in plain words

Think of a big office building with many companies. The building is one **process**. Each company has its own floor with a locked door. They share the lift and the electricity, but they cannot walk into each other's office. If one company leaves, the building owner clears that floor without closing the whole building.

- Each floor is an **AppDomain** in .NET Framework: a separate area inside one process, with its own loaded DLLs and its own static data.
- Talking to another floor needs the reception desk. That is **.NET Remoting**, which passes calls between AppDomains.

Modern .NET has one floor only. Inside it, you can put separate cupboards for different versions of the same files. You can also throw a cupboard away. That cupboard is an **AssemblyLoadContext (ALC)**: a group of loaded assemblies that can be kept apart from others and, if you allow it, unloaded.

## How it works

**AppDomains in .NET Framework:**

1. Every .NET Framework process starts with one **default AppDomain**.
2. Code can create more with `AppDomain.CreateDomain`. Each one has its own loaded assemblies, its own static fields and its own config.
3. Objects cannot cross directly. A class that inherits from `MarshalByRefObject` is passed as a **proxy**, so calls go across the boundary. A `[Serializable]` class is copied across.
4. You can unload a whole AppDomain with `AppDomain.Unload`. This is the only way to unload an assembly in .NET Framework.
5. In IIS, each ASP.NET web application runs in its own AppDomain inside the app pool's `w3wp.exe` process. When `web.config`, the `bin` folder or `App_Code` changes, ASP.NET unloads that AppDomain and starts a new one.

**AssemblyLoadContext in .NET Core 3.0 and later:**

1. A process has only one AppDomain. `AppDomain.CreateDomain` throws `PlatformNotSupportedException`.
2. Every app has the **default ALC**. Your app and its normal dependencies load there.
3. You can create your own ALC and load a plugin's DLLs into it. The plugin can use a different version of a package than your app.
4. If you create the ALC with `isCollectible: true`, you can call `Unload()`. The memory is freed only after nothing references the plugin's types any more, and the GC runs.
5. An ALC is not a security wall. Code in it can do anything the app can do.

```mermaid
flowchart TB
    subgraph FW[".NET Framework process (w3wp.exe)"]
        D1["Default AppDomain"]
        D2["AppDomain: Site A"]
        D3["AppDomain: Site B"]
    end
    subgraph NC[".NET Core / .NET 5+ process"]
        A1["Default ALC: app + its packages"]
        A2["Plugin ALC: plugin + Newtonsoft 12"]
        A3["Plugin ALC: other plugin + Newtonsoft 13"]
    end
```

## Code you would write at work

**.NET Framework 4.x:** run a plugin in its own AppDomain, then unload it:

```csharp
// The runner lives in the new domain; we talk to it through a proxy
public class PluginRunner : MarshalByRefObject
{
    public string Run(string pluginPath)
    {
        Assembly asm = Assembly.LoadFrom(pluginPath);
        Type type = asm.GetType("Plugins.ReportPlugin");
        var plugin = (IPlugin)Activator.CreateInstance(type);
        return plugin.Execute();
    }
}

AppDomain domain = AppDomain.CreateDomain("PluginDomain");
try
{
    var runner = (PluginRunner)domain.CreateInstanceAndUnwrap(
        typeof(PluginRunner).Assembly.FullName, typeof(PluginRunner).FullName);
    Console.WriteLine(runner.Run(@"C:\plugins\ReportPlugin.dll"));
}
finally
{
    AppDomain.Unload(domain); // unloads the plugin DLL and frees its memory
}
```

**.NET Core 3.0 and later:** a load context for one plugin. It finds the plugin's own dependencies from its `deps.json`:

```csharp
using System.Reflection;
using System.Runtime.Loader;

public class PluginLoadContext : AssemblyLoadContext
{
    private readonly AssemblyDependencyResolver _resolver;

    public PluginLoadContext(string pluginPath) : base(isCollectible: true) // allow Unload()
    {
        _resolver = new AssemblyDependencyResolver(pluginPath);
    }

    protected override Assembly? Load(AssemblyName name)
    {
        string? path = _resolver.ResolveAssemblyToPath(name);
        // null means "ask the default context", so shared contracts load only once
        return path != null ? LoadFromAssemblyPath(path) : null;
    }
}
```

Loading, running and unloading the plugin:

```csharp
using System.Reflection;
using System.Runtime.CompilerServices;

[MethodImpl(MethodImplOptions.NoInlining)] // keeps plugin references out of the caller
static WeakReference RunPlugin(string pluginPath)
{
    var context = new PluginLoadContext(pluginPath);
    Assembly asm = context.LoadFromAssemblyPath(pluginPath);
    Type type = asm.GetTypes().First(t => typeof(IPlugin).IsAssignableFrom(t) && !t.IsAbstract);

    var plugin = (IPlugin)Activator.CreateInstance(type)!;
    Console.WriteLine(plugin.Execute());

    context.Unload();                       // starts the unload
    // true = keep tracking until finalization is done
    return new WeakReference(context, trackResurrection: true);
}

WeakReference weak = RunPlugin(@"C:\plugins\ReportPlugin.dll");
for (int i = 0; weak.IsAlive && i < 10; i++)
{
    GC.Collect();                           // unload finishes only after a GC
    GC.WaitForPendingFinalizers();
}
```

`IPlugin` must live in a shared contracts DLL that loads in the default context. In the plugin's project, reference it with `<Private>false</Private>` and `<ExcludeAssets>runtime</ExcludeAssets>`, so the plugin does not ship its own copy.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 4.8.1 | Full AppDomains: create, isolate, unload. .NET Remoting between them. ASP.NET runs each site in its own AppDomain. Also used for partial-trust sandboxes, which are now obsolete. | "In our 4.6.1 app, a web.config change restarts the AppDomain, so InProc sessions are lost." |
| .NET Core 1.0 to 2.2 | One AppDomain only. `AssemblyLoadContext` exists, but you cannot unload it. | "Early .NET Core had no way to unload assemblies." |
| .NET Core 3.0 and later | Collectible ALCs with `Unload()`. `AssemblyDependencyResolver` reads a plugin's `deps.json`. | "From .NET Core 3.0 we can build plugins that load and unload." |
| .NET 5 to .NET 11 | Same model. Remoting and `CreateDomain` stay unsupported. The `AppDomain` class remains for `CurrentDomain`, its events and `BaseDirectory`. | "For real isolation in modern .NET we use separate processes or containers." |

## Interview questions

### Q1. What is an AppDomain?

**Say this first:** An AppDomain is an isolated area inside one .NET Framework process. Each AppDomain has its own loaded assemblies, static data and config. You can unload a whole AppDomain, which is the only way to unload assemblies in .NET Framework.

<details>
<summary>Deeper answer</summary>

AppDomains are lighter than processes, because many of them share one process. Objects cannot be shared directly between them. A `MarshalByRefObject` goes across as a proxy, and a `[Serializable]` object is copied. An unhandled exception in any thread still crashes the whole process, so AppDomains do not fully protect against crashes.

Even in .NET Core, `AppDomain.CurrentDomain` is still used for events like `UnhandledException`, `AssemblyResolve` and `ProcessExit`.

</details>

**Follow-ups:**
- What is the difference between a process and an AppDomain?
- What is `MarshalByRefObject`?

**Avoid saying:** "An AppDomain is the same as a thread." Threads can run code in any AppDomain. They are different ideas.

### Q2. Why does changing web.config restart an ASP.NET application?

**Say this first:** In .NET Framework, each ASP.NET site runs in its own AppDomain inside `w3wp.exe`. ASP.NET watches `web.config`, `bin` and `App_Code`. When one changes, it unloads the AppDomain and starts a new one, so in-memory data like InProc session and cache is lost.

<details>
<summary>Deeper answer</summary>

There are two kinds of restart:

- **AppDomain restart:** the site's AppDomain reloads. The worker process keeps running. Triggers: `web.config` change, new DLL in `bin`, `App_Code` change, or too many page recompiles.
- **App pool recycle:** IIS starts a new `w3wp.exe` process. Triggers: the schedule (every 1740 minutes by default), memory limits, or a manual recycle.

Both lose InProc session state. To keep sessions safe, use the SQL Server session state provider or a Redis provider such as Azure Cache for Redis.

</details>

**Follow-ups:**
- Where would you put sessions so they survive a restart?
- What event runs when the AppDomain shuts down? (`Application_End` in `Global.asax`.)

**Avoid saying:** "IIS restarts the whole server." Only the site's AppDomain or the worker process restarts.

### Q3. Does .NET Core support AppDomains? What replaces them?

**Say this first:** No. .NET Core and later have only one AppDomain per process, and `AppDomain.CreateDomain` throws `PlatformNotSupportedException`. For loading and unloading assemblies, use `AssemblyLoadContext`. For real isolation, use separate processes or containers.

<details>
<summary>Deeper answer</summary>

Microsoft dropped AppDomains because they were costly to keep and did not give strong safety. Each AppDomain feature has a modern replacement:

| AppDomain was used for | Use instead |
| --- | --- |
| Loading and unloading plugins | Collectible `AssemblyLoadContext` |
| Different versions of one DLL | A separate `AssemblyLoadContext` per plugin |
| Running untrusted code safely | A separate process or container |
| Calls between domains (Remoting) | HTTP, gRPC, or named pipes between processes |

</details>

**Follow-ups:**
- How would you move a .NET Framework plugin system to .NET 10?
- Why is .NET Remoting not in .NET Core?

**Avoid saying:** "AssemblyLoadContext is the same as AppDomain." It handles loading only. It gives no security isolation.

### Q4. What is AssemblyLoadContext, and when do you use it?

**Say this first:** An AssemblyLoadContext is a group of loaded assemblies in modern .NET. Every app has a default one. You create your own to load plugins, or to let a plugin use its own package versions. A collectible context also lets you unload that code later.

<details>
<summary>Deeper answer</summary>

Common uses:

- **Plugin systems:** each plugin in its own ALC, with its own dependencies.
- **Hot reload of rules or scripts:** load compiled code, then unload and load a new version.
- **Version conflicts:** a plugin needs `Newtonsoft.Json 12`, but the host uses `13`.

Key points:

- Override `Load` to choose where each dependency comes from. Return `null` to use the default context.
- Use `AssemblyDependencyResolver` so the plugin's `deps.json` is followed.
- The same type loaded in two contexts is two different types.

</details>

**Follow-ups:**
- What does `AssemblyLoadContext.Default` contain?
- What is the `Resolving` event for? (A last chance to find an assembly that the context could not find.)

**Avoid saying:** "You need an ALC for every normal app." Most apps only use the default one without knowing it.

### Q5. How do you unload an assembly in .NET Framework and in .NET Core?

**Say this first:** In .NET Framework, you cannot unload one assembly. You load it into a separate AppDomain and unload the whole AppDomain. In .NET Core 3.0 and later, you load it into a collectible AssemblyLoadContext and call `Unload()`.

<details>
<summary>Deeper answer</summary>

`Unload()` in modern .NET only starts the process. The memory is freed when:

- No object, delegate or `Type` from the plugin is still referenced.
- No thread is running the plugin's code.
- The GC has run.

Typical blockers are a host static field that holds a plugin object, and a plugin handler attached to a host event. A cache that stores the plugin's types also blocks it. Use a `WeakReference` to the context to check that the unload finished.

</details>

**Follow-ups:**
- Why does the sample use `[MethodImpl(MethodImplOptions.NoInlining)]`? (So no local variable in the caller keeps the plugin alive.)
- How do you test that a plugin really unloaded?

**Avoid saying:** "Call `Assembly.Unload()`." There is no such method in any .NET version.

### Q6. Why do you get "cannot cast IPlugin to IPlugin" in a plugin system?

**Say this first:** The `IPlugin` interface got loaded twice, once in the default context and once in the plugin's context. The runtime treats them as two different types, even with the same name. The fix is to load the shared contracts DLL only in the default context.

<details>
<summary>Deeper answer</summary>

A type's identity is its name plus the assembly it came from, plus the load context. So the host's `IPlugin` and the plugin's copy of `IPlugin` do not match. Fixes:

- In the plugin project, reference the contracts project with `<Private>false</Private>` and `<ExcludeAssets>runtime</ExcludeAssets>`, so its DLL is not copied.
- In the custom ALC's `Load` method, return `null` for the contracts assembly, so the default context serves it.

The same error happened in .NET Framework when one DLL was loaded with both `Load` and `LoadFrom`.

</details>

**Follow-ups:**
- What should a plugin contracts library contain? (Only interfaces and simple data types.)
- How do you version plugin contracts?

**Avoid saying:** "It is a bug in .NET." It is how type identity works.

### Q7. How do you safely run untrusted or unstable code in modern .NET?

**Say this first:** Run it in a separate process or a container, not in an AssemblyLoadContext. A process boundary protects memory and can be limited, killed and restarted. An ALC shares the same process, so a bad plugin can crash or slow the whole app.

<details>
<summary>Deeper answer</summary>

Options on Azure and Windows:

- A separate worker process that talks to the host over named pipes or gRPC.
- A container per job, for example in Azure Container Apps, with CPU and memory limits.
- Azure Functions, which in the isolated worker model runs your code in its own process, apart from the Functions host.

.NET Framework's partial-trust sandboxing, done with AppDomains and Code Access Security, is obsolete. Do not plan new work on it.

</details>

**Follow-ups:**
- What is the cost of a process boundary? (Slower calls and data must be serialized.)
- How would you limit how much memory a plugin uses?

**Avoid saying:** "An ALC sandbox keeps the app safe." It is not a security boundary.

## Mistakes in real projects

1. **Editing `web.config` on a live .NET Framework server during business hours.** Every user loses their InProc session. Fix: deploy config through the pipeline in a quiet window, and keep sessions in SQL Server or Redis.
2. **Plugin copies the contracts DLL into its own folder.** You get "cannot cast" errors. Fix: set `<Private>false</Private>` and `<ExcludeAssets>runtime</ExcludeAssets>` on that reference.
3. **Plugin never unloads.** The host keeps a plugin object in a static list or event. Fix: clear all references before `Unload()`, and test with a `WeakReference`.
4. **Porting AppDomain code as-is to .NET Core.** It compiles, then throws `PlatformNotSupportedException` at run time. Fix: run the .NET Upgrade Assistant or API analyzers early, and redesign with ALC or processes.
5. **Using an ALC to run customer scripts "safely".** One bad script takes down the API. Fix: run untrusted code in a separate process or container.

## Compare with

| | AppDomain (.NET Framework) | AssemblyLoadContext (.NET Core 3.0+) |
| --- | --- | --- |
| Many per process | Yes | Yes |
| Own static data | Yes | Yes, for types loaded in it |
| Unload | `AppDomain.Unload` | `Unload()` on a collectible context |
| Calls between them | .NET Remoting (proxy or copy) | Direct calls, through shared interfaces |
| Security isolation | Partial (obsolete sandboxing) | None |
| Typical use today | Old plugin systems, ASP.NET sites in IIS | Plugins, version isolation, unloadable code |

## Where I used this

- Has your team lost sessions after a `web.config` change or a deploy? What did you change after that?
- Does any of your projects load DLLs at run time, like plugins or customer-specific rules?
- If you moved that code to .NET 10, would you use an ALC or a separate process? Why?
- Have you used `AppDomain.CurrentDomain.UnhandledException` for logging?

## Remember this

- AppDomain = isolated area inside a .NET Framework process; unload it to unload its DLLs.
- In IIS, a `web.config`, `bin` or `App_Code` change restarts the site's AppDomain; InProc session is lost.
- .NET Core and later: one AppDomain; `CreateDomain` throws `PlatformNotSupportedException`.
- AssemblyLoadContext: load plugins, isolate versions, unload with `isCollectible: true`.
- ALC is not a sandbox; use a separate process or container for untrusted code.
