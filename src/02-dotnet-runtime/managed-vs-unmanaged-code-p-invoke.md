# Managed vs unmanaged code, P/Invoke

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your .NET app must print to a barcode printer. The printer company gives you only a C++ DLL. There is no NuGet package and no .NET class. You still need to call that DLL from C#.

Another day, a report job creates Excel files with Office interop. After a week, the server has 200 `EXCEL.EXE` processes in Task Manager, and it slows down. Both problems come from the line between **managed** and **unmanaged** code. You need to know how to cross that line and how to clean up after.

## The idea in plain words

Think of a housing society with a security guard. Inside the gate, the society staff cleans the common areas every day. You do not need to throw away your own garbage from the corridors. Outside the gate, on the main road, nobody cleans up after you. If you drop something there, it stays.

- Inside the gate is **managed code**. The CLR cleans memory for you with the garbage collector.
- Outside the gate is **unmanaged code**, like C or C++ DLLs and Windows APIs. You must free what you take.
- The gate is **P/Invoke** and **COM interop**. They let your code go out and come back.
- The guard's register is **marshaling**. It converts your data at the gate, so both sides understand it.

**Managed code** is code that runs under the CLR, with garbage collection and type safety. **Unmanaged code** runs directly on the operating system, and it manages its own memory. **P/Invoke** (platform invoke) is the .NET feature that lets managed code call functions in native DLLs.

## How it works

1. **You declare the native function.** You write a C# method signature with `extern` and the `[DllImport]` attribute. The attribute names the DLL, for example `kernel32.dll`.
2. **The CLR loads the DLL.** On the first call, the CLR finds and loads the native DLL. If it cannot find it, you get `DllNotFoundException`. If the function name is wrong, you get `EntryPointNotFoundException`.
3. **Marshaling converts the data.** **Marshaling** means converting data between .NET types and native types. For example, with `CharSet.Unicode` a .NET `string` becomes a C `wchar_t*`. A .NET `bool` becomes a 4-byte Windows `BOOL` by default.
4. **The native code runs.** The GC does not track memory that the native code allocates.
5. **The result comes back.** It is marshaled back into .NET types.
6. **You clean up native resources.** You free handles and memory yourself, usually with `IDisposable` and `SafeHandle`.

```mermaid
flowchart LR
    A["C# code (managed)"] -->|"call extern method"| B["Marshaler converts arguments"]
    B --> C["Native DLL (unmanaged)"]
    C -->|"return value"| D["Marshaler converts result"]
    D --> A
    C -.->|"native memory and handles: you must free them"| E["Dispose / SafeHandle"]
```

COM is another kind of unmanaged code. **COM** (Component Object Model) is an older Windows way to share objects between programs. Office, many scanners and old VB6 components use COM. To call a COM object, .NET creates a **Runtime Callable Wrapper (RCW)**. To let COM call your .NET object, .NET creates a **COM Callable Wrapper (CCW)**.

## Code you would write at work

Calling a Windows API with `DllImport`. This works in .NET Framework 4.x and in all modern .NET versions on Windows:

```csharp
using System.Runtime.InteropServices;

internal static class NativeMethods
{
    // SetLastError lets us read the Windows error code after a failure
    [DllImport("kernel32.dll", SetLastError = true)]
    internal static extern bool Beep(uint frequency, uint durationMs);
}

// Usage
if (!NativeMethods.Beep(750, 300))
{
    int error = Marshal.GetLastWin32Error(); // .NET 6+ also has Marshal.GetLastPInvokeError()
    throw new System.ComponentModel.Win32Exception(error);
}
```

The same call with `LibraryImport` (.NET 7 and later). A source generator writes the marshaling code at build time, so it is faster and works with Native AOT:

```csharp
// Needs <AllowUnsafeBlocks>true</AllowUnsafeBlocks> in the .csproj
internal static partial class NativeMethods
{
    [LibraryImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)] // say exactly how bool is passed
    internal static partial bool Beep(uint frequency, uint durationMs);
}
```

Owning native memory safely. The finalizer is a safety net if someone forgets `Dispose` (C# 7.3, works on .NET Framework 4.6.1):

```csharp
public sealed class NativeBuffer : IDisposable
{
    private IntPtr _pointer;

    public NativeBuffer(int size)
    {
        _pointer = Marshal.AllocHGlobal(size); // GC does not know about this memory
    }

    public void Dispose()
    {
        Free();
        GC.SuppressFinalize(this); // already cleaned, so skip the finalizer
    }

    ~NativeBuffer() => Free(); // runs only if Dispose was not called

    private void Free()
    {
        if (_pointer != IntPtr.Zero)
        {
            Marshal.FreeHGlobal(_pointer);
            _pointer = IntPtr.Zero;
        }
    }
}
```

Releasing COM objects from Office interop, so `EXCEL.EXE` does not stay alive:

```csharp
var excel = new Excel.Application();
Excel.Workbooks books = excel.Workbooks;   // keep each COM object in a variable
Excel.Workbook book = books.Open(path);
try
{
    // ... read cells ...
}
finally
{
    book.Close(false);
    excel.Quit();
    Marshal.ReleaseComObject(book);   // release in reverse order
    Marshal.ReleaseComObject(books);
    Marshal.ReleaseComObject(excel);
}
```

On a server, prefer a library such as the Open XML SDK or ClosedXML. Microsoft does not recommend running Office automation on servers.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `DllImport` with run-time marshaling. Full COM interop. `Marshal.GetLastWin32Error()` for errors. Watch the "Prefer 32-bit" setting for 32-bit DLLs. | "We call a vendor C++ DLL with DllImport, and we release Office COM objects in finally blocks." |
| .NET Core 3.0 and later | `DllImport` works on Windows, Linux and macOS. `NativeLibrary` class loads native libraries by path. COM works on Windows only. | "In .NET Core, P/Invoke also works on Linux, for example calling libc." |
| .NET 6 | `Marshal.GetLastPInvokeError()` added. | "There is a cross-platform way to read the last error." |
| .NET 7 and later | `LibraryImport` source generator. Function pointers (`delegate* unmanaged`, C# 9 and .NET 5) give fast callbacks. | "For new code we use LibraryImport. It generates marshaling code at compile time and works with Native AOT." |

## Interview questions

### Q1. What is the difference between managed and unmanaged code?

**Say this first:** Managed code runs under the CLR. The CLR gives it garbage collection, type safety and exception handling. Unmanaged code, like C++ or Windows APIs, runs directly on the OS and must free its own memory.

<details>
<summary>Deeper answer</summary>

All C#, VB.NET and F# code is managed. It compiles to IL, and the CLR runs it. Unmanaged code is compiled straight to machine code. It can use pointers freely, so it can also corrupt memory.

**Unmanaged resources** are things the GC cannot clean, even when a managed object holds them. Examples: file handles, window handles, native memory, and sockets. Classes such as `FileStream` and `SqlConnection` wrap these resources. That is why they implement `IDisposable`.

</details>

**Follow-ups:**
- Is `unsafe` C# code managed or unmanaged? (Still managed. It runs under the CLR, but you can use pointers.)
- Why does `SqlConnection` need `Dispose` if it is a managed class?

**Avoid saying:** "Unmanaged code means code without exception handling." The difference is who manages memory and execution.

### Q2. What is P/Invoke, and how do you use it?

**Say this first:** P/Invoke, or platform invoke, lets C# call functions in native DLLs. You declare a `static extern` method with the `[DllImport]` attribute and the DLL name. The CLR loads the DLL and marshals the arguments for you.

<details>
<summary>Deeper answer</summary>

Key settings on `DllImport`:

- `CharSet`: how strings are passed. `CharSet.Unicode` for Windows "W" functions.
- `SetLastError = true`: saves the native error code so you can read it with `Marshal.GetLastWin32Error()`.
- `EntryPoint`: the real function name, if your C# name differs.
- `CallingConvention`: rarely needed on 64-bit.

Common errors:

- `DllNotFoundException`: the DLL is not on the path or not next to the app.
- `EntryPointNotFoundException`: the function name is wrong.
- `BadImageFormatException`: 32-bit and 64-bit mismatch.

For Windows signatures, Microsoft's CsWin32 source generator can write them for you. Always check hand-written signatures against Microsoft's docs.

</details>

**Follow-ups:**
- What is the difference between `DllImport` and `LibraryImport`?
- How do you call a native library on Linux? (Same `DllImport`, with the library name, such as `libc`.)

**Avoid saying:** "P/Invoke is the same as COM interop." P/Invoke calls flat C functions. COM interop calls COM objects through wrappers.

### Q3. How do you release unmanaged resources correctly?

**Say this first:** Implement `IDisposable` and free the resource in `Dispose`. Call it with a `using` block. For native handles, wrap them in a `SafeHandle`, because it closes the handle even if someone forgets to call `Dispose`.

<details>
<summary>Deeper answer</summary>

The full **dispose pattern** has three parts:

1. `Dispose()` frees the resource and calls `GC.SuppressFinalize(this)`.
2. A **finalizer** (`~ClassName()`) frees the resource if `Dispose` was never called. It runs later, on the GC's finalizer thread.
3. A flag stops double frees.

A `SafeHandle` is a ready-made class for this. It has its own finalizer and is safe even if a thread aborts in the middle. So your own class usually needs no finalizer. It holds a `SafeHandle` and disposes it.

```csharp
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;

internal sealed class SafeMappingHandle : SafeHandleZeroOrMinusOneIsInvalid
{
    public SafeMappingHandle() : base(ownsHandle: true) { }

    protected override bool ReleaseHandle() => CloseHandle(handle);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr handle);
}
```

</details>

**Follow-ups:**
- Why is a finalizer not enough by itself? (You do not know when it will run.)
- What does `GC.SuppressFinalize` do?

**Avoid saying:** "The GC will free native memory eventually." It frees managed memory only.

### Q4. What is marshaling?

**Say this first:** Marshaling is converting data between .NET types and native types when you cross the managed and unmanaged line. For example, a .NET string becomes a native character pointer. Simple types like `int` and `double` need no conversion, so they are fast.

<details>
<summary>Deeper answer</summary>

- **Blittable types** have the same layout in memory on both sides: `int`, `long`, `double`, `IntPtr`, and structs made only of these. They are copied or pinned with no conversion.
- **Non-blittable types** need conversion: `string`, `bool`, arrays of non-blittable types, and classes.
- For structs, use `[StructLayout(LayoutKind.Sequential)]` so fields stay in the order the native code expects.
- `[MarshalAs(...)]` tells the marshaler exactly how to convert, for example `UnmanagedType.LPWStr` for a string.

While native code uses a managed buffer, the GC must not move it. The marshaler **pins** it, which means it fixes it in place for the call.

</details>

**Follow-ups:**
- What is pinning, and why does it matter for the GC?
- What does `StructLayout` do?

**Avoid saying:** "Marshaling is serialization to JSON." It is about memory layout at the native boundary.

### Q5. What is COM interop? Why do Excel processes stay open?

**Say this first:** COM interop lets .NET use COM objects, like Office, through a Runtime Callable Wrapper. Each COM object you touch has a reference count. If you do not release every one, Excel stays running after your code ends.

<details>
<summary>Deeper answer</summary>

A line like `excel.Workbooks.Open(path)` creates a hidden `Workbooks` COM object that you never release. Fixes:

- Keep every COM object in a variable, and avoid chains of two dots.
- Call `Marshal.ReleaseComObject` on each one in a `finally` block, in reverse order.
- Call `Quit()` on the application.

The better fix on servers is to avoid Office automation. Use the Open XML SDK, ClosedXML or a similar library. These work without Office installed.

The reverse direction also exists. A **COM Callable Wrapper** lets old COM clients, like VB6 or classic ASP, call a .NET class. You mark the class `[ComVisible(true)]` and register it.

</details>

**Follow-ups:**
- What is the "two dots" rule?
- Does COM interop work on Linux? (No. COM is Windows only.)

**Avoid saying:** "Call `GC.Collect()` to close Excel." It may help by accident, but releasing COM objects is the real fix.

### Q6. What causes BadImageFormatException with native DLLs?

**Say this first:** It usually means a 32-bit and 64-bit mismatch. A 64-bit process cannot load a 32-bit native DLL, and a 32-bit process cannot load a 64-bit one. You fix it by matching the app's platform target to the DLL.

<details>
<summary>Deeper answer</summary>

In .NET Framework projects, check **Platform target** (Any CPU, x86, x64) and the **Prefer 32-bit** box in project properties. In IIS, check the app pool setting **Enable 32-Bit Applications**. In modern .NET, the runtime you start (x86 or x64 `dotnet`) decides the process bitness. Ship the native DLL in the right `runtimes/<rid>/native` folder of a NuGet package for each platform.

</details>

**Follow-ups:**
- What does "Any CPU, Prefer 32-bit" mean? (Runs as 32-bit even on a 64-bit OS.)
- How do you check if a process is 64-bit? (`Environment.Is64BitProcess`.)

**Avoid saying:** "The DLL is corrupted." That is rarely the cause.

### Q7. What is the difference between DllImport and LibraryImport?

**Say this first:** `DllImport` creates marshaling code at run time. `LibraryImport`, from .NET 7, uses a source generator to write that code at build time. So `LibraryImport` is faster to start, easier to debug, and works with Native AOT.

<details>
<summary>Deeper answer</summary>

`LibraryImport` methods must be `static partial`, and the project needs `AllowUnsafeBlocks`. It does not guess some conversions that `DllImport` guessed. For example, you must say how a `bool` is passed with `MarshalAs`. For strings you set `StringMarshalling = StringMarshalling.Utf16` or `Utf8`. In .NET Framework, only `DllImport` exists.

</details>

**Follow-ups:**
- Why does Native AOT prefer source-generated code? (No code generation at run time.)
- What are function pointers in C# 9?

**Avoid saying:** "LibraryImport works on .NET Framework." It needs .NET 7 or later.

## Mistakes in real projects

1. **Not releasing Office COM objects.** `EXCEL.EXE` processes pile up on the server. Fix: release each COM object in `finally`, or better, use Open XML SDK or ClosedXML.
2. **Wrong bitness.** The app runs fine on a developer machine and fails in IIS with `BadImageFormatException`. Fix: match the platform target and the app pool 32-bit setting to the native DLL.
3. **Freeing native memory twice, or never.** Fix: use `SafeHandle`, or the dispose pattern with a flag, and always call `Dispose` with `using`.
4. **Wrong string type.** Calling an ANSI function with Unicode strings gives garbage text. Fix: set `CharSet.Unicode` and call the "W" version of the Windows function.
5. **Native DLL not copied on deploy.** The Azure DevOps build output does not include it, so production throws `DllNotFoundException`. Fix: add the DLL to the project with "Copy to Output Directory", or ship it in a NuGet package.

## Compare with

| | P/Invoke | COM interop |
| --- | --- | --- |
| What you call | Flat C functions in a DLL | COM objects (Office, old components) |
| How you set it up | `DllImport` or `LibraryImport` declaration | Add a COM reference; Visual Studio makes an interop assembly |
| Wrapper | None; marshaler converts each call | Runtime Callable Wrapper (RCW) |
| Cleanup | Free handles and memory yourself | `Marshal.ReleaseComObject` |
| Platforms | Windows, Linux, macOS (modern .NET) | Windows only |

## Where I used this

- Did you call any Windows API or vendor DLL from C#? What did it do, and what broke at first?
- Have you seen a process like `EXCEL.EXE` stay alive on a server? How did you fix it?
- Did you ever hit `BadImageFormatException`? What was the bitness setting?
- Which classes in your project implement `IDisposable` because they hold native resources?

## Remember this

- Managed = runs under the CLR with GC. Unmanaged = native code; you free it yourself.
- P/Invoke: `[DllImport("x.dll")] static extern ...`; .NET 7+ prefers `[LibraryImport]`.
- Marshaling converts data at the boundary; blittable types like `int` need no conversion.
- Native handles go in `SafeHandle`; your class implements `IDisposable`.
- COM objects need `Marshal.ReleaseComObject`; avoid Office automation on servers.
