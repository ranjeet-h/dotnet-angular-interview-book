# Modern C# in one place

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You open a new .NET 8 project. `Program.cs` has no `class Program` and no `Main` method. Files have no `using System;` at the top. A service class has its constructor parameters right next to the class name. A list is created with square brackets, like `[1, 2, 3]`.

Your .NET Framework 4.6.1 code looks very different. Interviewers know this. They ask, "What is new in C#?" to see if you keep up. This page covers the five features you will see in every new project, plus the version facts behind them.

## The idea in plain words

Think of a printed railway ticket from the 1990s and a ticket on your phone today. Both get you on the train. The journey is the same. The new ticket just drops the parts nobody needed to repeat every time.

Modern C# is the same. Most new features do not change what your program does. They remove repeated lines that the compiler can write for you.

**Syntactic sugar** means a shorter way to write code that the compiler turns into the longer form. Most features on this page are syntactic sugar. That is why many of them work on old runtimes too.

## How it works

The five features, one by one:

1. **Top-level statements (C# 9).** You write code straight into `Program.cs`, with no class and no `Main`. The compiler creates a hidden `Program` class and a `Main` method around your code. Only one file in a project may do this.
2. **Global usings (C# 10).** `global using System.Text.Json;` in one file works for every file in the project. **Implicit usings** is a .NET 6 SDK setting that adds common global usings for you, like `System`, `System.Linq` and `System.Collections.Generic`.
3. **File-scoped namespaces (C# 10).** `namespace Shop.Orders;` with a semicolon puts the whole file in that namespace. You lose one level of curly braces and indentation.
4. **Primary constructors (C# 12 for classes and structs).** You put the constructor parameters right after the class name. The parameters are in scope in the whole class body. Records have had this since C# 9.
5. **Collection expressions (C# 12).** `[1, 2, 3]` creates an array, a `List<T>`, a `Span<T>` and more. The **spread** element `..other` copies all items from another collection into the new one.

```mermaid
flowchart LR
    A[Your short code] --> C[C# compiler]
    C --> B[Long form: Program class, Main, usings, constructor, fields]
    B --> IL[Same IL as before]
```

**IL (Intermediate Language)** is the code the compiler produces, which the runtime then runs. For most of these features, the IL is the same as if you had written the long form yourself.

## Code you would write at work

**Before and after, in one service.** First the classic style, as on .NET Framework 4.6.1 with C# 7.3:

```csharp
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Shop.Orders
{
    public class OrderService
    {
        private readonly IOrderRepository _repository;
        public OrderService(IOrderRepository repository) { _repository = repository; }

        public Task<List<Order>> GetOpenAsync() => _repository.FindAsync(new List<string> { "New", "Paid" });
    }
}
```

The same class in modern style (.NET 8 and later, C# 12, implicit usings on):

```csharp
namespace Shop.Orders;                              // file-scoped namespace, one less indent

public class OrderService(IOrderRepository repository) // primary constructor
{
    public Task<List<Order>> GetOpenAsync() =>
        repository.FindAsync(["New", "Paid"]);       // collection expression; no usings needed
}
```

**Top-level statements in an ASP.NET Core `Program.cs`:**

```csharp
// .NET 6 and later. The compiler wraps this in a hidden Program class and Main method.
var builder = WebApplication.CreateBuilder(args);    // args comes from the hidden Main
builder.Services.AddControllers();

var app = builder.Build();
app.MapControllers();
await app.RunAsync();                                // await is allowed; Main becomes async

// Types must come after the statements.
public partial class Program { }                     // lets integration tests reference Program
```

**One file for project-wide usings:**

```csharp
// GlobalUsings.cs
global using System.Text.Json;
global using Microsoft.EntityFrameworkCore;
global using Json = System.Text.Json.JsonSerializer; // a global alias works too
```

**Collection expressions and spread:**

```csharp
int[] firstBatch = [101, 102];
List<int> allIds = [..firstBatch, 103, ..GetLateIds()]; // spread copies items in order
string[] none = [];                                    // empty, without new string[0]
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# 7.3 by default) | Classic style only, out of the box. You can set a higher `<LangVersion>` with a recent Visual Studio. Syntax-only features then work. Features that need runtime support, like default interface methods, do not. Microsoft does not officially support this. | "Our 4.6.1 app uses C# 7.3. Some teams raise LangVersion, but it is unsupported, so we kept to 7.3." |
| .NET Core 3.x (C# 8) | Nullable reference types, switch expressions, `using` declarations, ranges, async streams, default interface methods. | "C# 8 brought nullable reference types and switch expressions." |
| .NET 5 (C# 9) | Top-level statements, records, `init`, target-typed `new()`, better pattern matching. | "Top-level statements and records came in C# 9." |
| .NET 6 (C# 10) | Global usings, implicit usings in the SDK, file-scoped namespaces, record structs. New templates use top-level statements. | ".NET 6 templates look very different because of these three features." |
| .NET 7 (C# 11) | Raw string literals, `required` members, list patterns, UTF-8 literals. | "`required` makes the compiler check that a property is set." |
| .NET 8 (C# 12) | Primary constructors for classes and structs, collection expressions, alias any type. | "C# 12 gave classes primary constructors and added collection expressions." |
| .NET 9 (C# 13) | `params` with spans and collections, the new `Lock` type, ref structs allowed in more places. | "C# 13 was a smaller release." |
| .NET 10 (C# 14) | The `field` keyword in properties, extension members, null-conditional assignment like `a?.B = c`. | "C# 14 finished the `field` keyword, so I rarely need a backing field now." |
| .NET 11 (C# 15) | Union types, `closed` class hierarchies, extension indexers, labeled `break` and `continue`, collection expression arguments. | "C# 15 added union types. I check the release notes before I use them." |

Each .NET version has a **default C# version**. The SDK picks it from the target framework. You can change it with `<LangVersion>` in the `.csproj` file.

## Interview questions

### Q1. What are top-level statements, and what does the compiler do with them?

**Say this first:** Top-level statements let you write code straight into `Program.cs`, without a class or a `Main` method. The compiler creates a hidden `Program` class and a `Main` method for you. Only one file in a project can have them.

<details>
<summary>Deeper answer</summary>

- `args` is still there. It comes from the hidden `Main(string[] args)`.
- If you use `await`, the hidden `Main` becomes `async Task Main`.
- If you `return 1;`, `Main` returns `int`. That number is the exit code.
- A method you write there becomes a **local function**, a method inside another method. So you cannot overload it.
- Classes and other types must come after the statements, in the same file or in other files.

Integration tests with `WebApplicationFactory<Program>` need to see the `Program` class. Older templates added `public partial class Program { }` at the end of the file for this. Check the docs for your version, because newer versions may handle it for you.

</details>

**Follow-ups:**
- Can two files have top-level statements? (No, that is a compile error.)
- Is this slower than a normal `Main`? (No, the IL is the same.)

**Avoid saying:** "There is no Main method any more." There is one. The compiler writes it.

### Q2. What is the difference between global usings and implicit usings?

**Say this first:** A global using is a C# 10 language feature. You write `global using X;` once, and every file in the project gets it. Implicit usings is an SDK setting from .NET 6. It creates a set of global usings for you, based on the project type.

<details>
<summary>Deeper answer</summary>

Implicit usings are turned on in the `.csproj`:

```xml
<PropertyGroup>
  <ImplicitUsings>enable</ImplicitUsings>
</PropertyGroup>
<ItemGroup>
  <Using Include="System.Text.Json" />       <!-- add your own -->
  <Using Remove="System.Net.Http" />         <!-- remove one you do not want -->
</ItemGroup>
```

The SDK writes a file named `<Project>.GlobalUsings.g.cs` in the `obj` folder. A console app gets `System`, `System.IO`, `System.Linq`, `System.Collections.Generic`, `System.Net.Http`, `System.Threading` and `System.Threading.Tasks`. A web project gets more, such as `Microsoft.AspNetCore.Builder`.

Most teams keep their own global usings in one file, like `GlobalUsings.cs`. Then everyone knows where to look.

</details>

**Follow-ups:**
- Can a global using cause name clashes? (Yes, two namespaces with the same type name. Use an alias.)
- Where do you see which usings were added? (In `obj`, in the generated `.g.cs` file.)

**Avoid saying:** "Global usings make the app bigger or slower." They only change how names are found at compile time.

### Q3. Why use file-scoped namespaces?

**Say this first:** `namespace Shop.Orders;` puts the whole file in that namespace without curly braces. This removes one level of indentation in every file. The code is the same after compiling.

<details>
<summary>Deeper answer</summary>

Rules:

- Only one file-scoped namespace per file.
- It must come before any type in the file.
- You cannot mix it with a block-style `namespace { }` in the same file.

The gain looks small. But in a large codebase, every class moves four spaces to the left. Diffs and code reviews are easier to read. You can change a whole solution at once with an `.editorconfig` rule and a code cleanup in Visual Studio.

</details>

**Follow-ups:**
- What is the `.editorconfig` setting for this? (`csharp_style_namespace_declarations = file_scoped`.)
- Does this change the namespace names in the compiled DLL? (No.)

**Avoid saying:** "It makes the namespace private to the file." It does not. It is only shorter syntax.

### Q4. What are primary constructors, and how are they different in a class and in a record?

**Say this first:** A primary constructor puts the constructor parameters right after the type name. In a record, each parameter becomes a public property. In a class or struct, the parameters are only in scope inside the class body. No property is created.

<details>
<summary>Deeper answer</summary>

```csharp
public record Customer(string Name, string City);       // C# 9: public init properties

public class InvoiceService(IInvoiceRepository repository) // C# 12: just a parameter
{
    public Task<Invoice?> GetAsync(int id) => repository.FindAsync(id);
}
```

Things to know for a class:

- The parameter is **not** `readonly`. Code in the class can assign to it. If you want safety, copy it into a field: `private readonly IInvoiceRepository _repository = repository;`.
- If the parameter is used in a method, the compiler stores it in a hidden field. If it is only used to set a field, no hidden field is made.
- Any other constructor must call the primary one with `: this(...)`.

Primary constructors fit DI well. A service that only stores its dependencies loses five or six lines.

</details>

**Follow-ups:**
- Can you validate a primary constructor parameter? (Yes, in a field or property initializer, like `?? throw new ArgumentNullException(...)`.)
- Can a struct have a primary constructor? (Yes, since C# 12.)

**Avoid saying:** "The parameters become private readonly fields." They become captured parameters that can be changed. That is a common trap.

### Q5. What are collection expressions, and what does the spread do?

**Say this first:** Collection expressions use square brackets to create a collection, like `int[] ids = [1, 2, 3];`. The same syntax works for arrays, lists, spans and more. The spread `..other` copies all items of another collection into the new one.

<details>
<summary>Deeper answer</summary>

```csharp
int[] a = [1, 2];
List<int> b = [..a, 3];                    // 1, 2, 3
ImmutableArray<int> c = [..b, 4];          // works with immutable collections too
Span<int> d = [5, 6];                      // may be created on the stack
```

The target type decides what gets created. So this does not compile: `var x = [1, 2];`. The compiler cannot tell if you want an array, a list or a span.

The compiler also picks a fast way to build each type. For example, `[]` for an array can reuse one shared empty array instead of creating a new one.

</details>

**Follow-ups:**
- How do you make your own collection type support this? (The `CollectionBuilder` attribute.)
- Is the spread a deep copy? (No. Items are copied; reference-type items still point to the same objects.)

**Avoid saying:** "This is the same as JavaScript arrays." The syntax looks close, but the C# target type decides the real collection.

### Q6. Which C# version goes with which .NET version? Can you use C# 12 on .NET Framework 4.6.1?

**Say this first:** .NET Framework defaults to C# 7.3. .NET Core 3 uses C# 8 and .NET 5 uses C# 9. After that, each .NET version adds one: .NET 10 has C# 14 and .NET 11 has C# 15. On .NET Framework you can raise `<LangVersion>`, and syntax-only features work. But Microsoft does not support it, and runtime features like default interface methods will not work.

<details>
<summary>Deeper answer</summary>

What happens on .NET Framework 4.6.1 with a higher `LangVersion`:

| Works | Needs extra types or packages | Does not work |
| --- | --- | --- |
| Switch expressions, file-scoped namespaces, target-typed `new()`, primary constructors, top-level statements | Records and `init` need an `IsExternalInit` class. Ranges need `Index` and `Range`. Async streams need `Microsoft.Bcl.AsyncInterfaces`. | Default interface methods. Anything else that needs runtime changes. |

Some teams add a package like PolySharp. It adds the missing attribute and helper types to the project.

In an interview, show you know the risk. Unsupported means Microsoft will not fix problems you hit. Many teams keep 7.3 on .NET Framework and use modern C# only in .NET 8 or later projects.

</details>

**Follow-ups:**
- Where is the default C# version decided? (By the SDK, from the target framework.)
- Why does `LangVersion latest` on a build server give different results? (It depends on the compiler version installed there.)

**Avoid saying:** "C# version and .NET version are the same thing." The language and the runtime are separate. They just ship together.

### Q7. What is new in C# 13 and C# 14 that you would use?

**Say this first:** C# 14, with .NET 10, finished the `field` keyword. Now a property can add logic without a separate backing field. It also added extension members and null-conditional assignment. C# 13 added `params` for spans and collections, and a new `Lock` type for the `lock` statement.

<details>
<summary>Deeper answer</summary>

```csharp
// C# 14: field means the hidden backing field of this property
public string Name
{
    get;
    set => field = value?.Trim() ?? throw new ArgumentNullException(nameof(value));
}

// C# 14: assign only if customer is not null
customer?.LastSeen = DateTime.UtcNow;

// C# 13: params with a span, so the call creates no array on the heap
public static int Sum(params ReadOnlySpan<int> values) { /* ... */ return 0; }
```

**Extension members** in C# 14 let you add extension properties, not only extension methods, using a new `extension` block. Check the docs for your version before using it in production code.

</details>

**Follow-ups:**
- Why is a `Lock` object better than `lock (new object())`? (It is made for locking and can be faster.)
- What would break if a class already had a member called `field`? (Inside a property, the keyword wins. Use `this.field` or `@field` for the member.)

**Avoid saying:** "I have not looked at anything after C# 8." Even if your project is old, show that you follow the language.

### Q8. How would you bring modern C# style into an old codebase?

**Say this first:** First, move the project to SDK-style `.csproj` and, if possible, to .NET 8 or later. Then change style in small, separate pull requests, one feature at a time. Use `.editorconfig` rules and Visual Studio code cleanup so the change is mechanical, and keep behaviour changes out of those PRs.

<details>
<summary>Deeper answer</summary>

A safe order:

1. **Project file.** Move to SDK-style `.csproj`. This is needed for implicit usings and is simpler to read.
2. **Pure style changes.** File-scoped namespaces and global usings. They touch many files but change no behaviour.
3. **Nullable reference types.** Turn them on one project or folder at a time with `#nullable enable`. Fix warnings slowly.
4. **New code first.** Use primary constructors and collection expressions in new classes. Change old classes only when you touch them anyway.

Keep each PR either "style only" or "logic only". Reviewers can then approve the big style PR quickly. In Azure DevOps, a build pipeline that runs `dotnet format --verify-no-changes` stops new code from drifting back.

</details>

**Follow-ups:**
- How do you stop a style PR from causing merge conflicts? (Do it when few branches are open, and merge fast.)
- How do you enforce the style? (`.editorconfig` with warnings as errors in CI.)

**Avoid saying:** "We rewrote everything in the new style in one go." Large mixed changes hide real bugs from reviewers.

## Mistakes in real projects

1. **Changing a primary constructor parameter by mistake.** A method assigns to the parameter, and later calls see the new value. Fix: copy it into a `private readonly` field when it must not change.
2. **Global usings spread across many files.** Nobody knows where a namespace comes from. Fix: keep all global usings in one `GlobalUsings.cs` or in the `.csproj`.
3. **Implicit usings causing name clashes.** A class called `Task` or `Timer` in your code now clashes with `System.Threading.Tasks.Task`. Fix: rename it, or remove that using with `<Using Remove="..." />`.
4. **Raising `LangVersion` on .NET Framework without telling the team.** One build server has an old compiler and the build breaks. Fix: pin the SDK with a `global.json` file, or keep the default C# version.
5. **Mixing style and logic changes in one PR.** The reviewer cannot see the one real change among 300 files. Fix: separate PRs.

## Compare with

| Feature | Old way (C# 7.3) | New way | Since |
| --- | --- | --- | --- |
| Entry point | `class Program { static void Main() }` | Top-level statements | C# 9 |
| Usings | `using X;` in every file | `global using X;` once, or implicit usings | C# 10, .NET 6 SDK |
| Namespace | `namespace X { ... }` | `namespace X;` | C# 10 |
| Constructor | Fields plus a constructor that sets them | `class Service(IRepo repo)` | C# 12 |
| New list | `new List<int> { 1, 2 }` | `[1, 2]` | C# 12 |
| Backing field | `private string _name;` plus full property | `field` keyword | C# 14 |

## Where I used this

- Which C# version does your current project use? Check `<LangVersion>` in the `.csproj`, or the default for 4.6.1, which is 7.3.
- Have you started a new .NET 6 or later project, like a small API or a tool? Which of these features did the template give you?
- Did your team ever argue about code style? How did you agree, and did you add an `.editorconfig`?
- If your app moves to .NET 8 or later, which modern feature would you add first, and why?

## Remember this

- .NET Framework = C# 7.3 by default. .NET 5 = C# 9, then plus one per version: .NET 10 = C# 14, .NET 11 = C# 15.
- Top-level statements: the compiler writes `Program` and `Main` for you.
- Global usings are C# 10. Implicit usings are a .NET 6 SDK setting that creates them.
- Class primary constructor parameters are not properties and not `readonly`.
- Collection expressions `[1, 2]` need a target type. `var x = [1, 2];` does not compile.
