# Question index

> Type: Guide · Checked on: 2026-12-23

Every interview question in the book. Open the page title to read the answers.

## Part 1. C# language

### [Types and variables](../01-csharp/types-and-variables.md)

- What is the difference between int and Int32?
- When do you use decimal, double and float?
- What is var? Is it the same as dynamic?
- What is the difference between int.Parse, int.TryParse and Convert.ToInt32?
- What happens when an int overflows?
- What are the default values of types? Can you use a local variable before giving it a value?
- What are implicit and explicit conversions?

### [Value types vs reference types, boxing and unboxing](../01-csharp/value-types-vs-reference-types-boxing-and-unboxing.md)

- What is the difference between a value type and a reference type?
- What is boxing and unboxing? Why does it matter?
- What happens here: `object o = 5; long l = (long)o;`?
- If you pass an object to a method and change it, does the caller see the change?
- When would you create a struct instead of a class?
- How does equality work for value types and reference types?
- Where does a value type live: on the stack or the heap?

### [Operators and null operators (?., ??, ??=)](../01-csharp/operators-and-null-operators.md)

- What does the ?. operator do?
- What is the difference between ?? and ??=?
- What is the result of `int? a = null; int r = a ?? 0 + 5;`? What if a is 2?
- What is the difference between i++ and ++i?
- What is the difference between && and &?
- What does 7 / 2 give in C#? And -7 % 3?
- What is the ! operator after a variable, like name!.Length?

### [Loops, break and continue](../01-csharp/loops-break-and-continue.md)

- What is the difference between break and continue?
- How do you break out of two nested loops?
- What is the difference between for and foreach?
- What happens if you remove an item from a list inside foreach?
- What does this print? `for (int i = 0; i < 3; i++) actions.Add(() => Console.Write(i));`
- When would you use do-while instead of while?
- Why is calling the database inside a loop a problem?

### [Arrays: single, multi-dimensional and jagged](../01-csharp/arrays-single-multi-dimensional-and-jagged.md)

- What is the difference between a multi-dimensional array and a jagged array?
- What is the difference between Length, GetLength, Rank and Count?
- What is the difference between an array, an ArrayList and a `List<T>`?
- Can you change the size of an array?
- Are arrays value types or reference types? What happens when you copy one?
- What is array covariance, and why can it throw an exception?
- What do ^1 and 1..3 mean on an array?

### [Enums](../01-csharp/enums.md)

- What is an enum, and why do we use it?
- What is the default value of an enum, and why should you define a zero member?
- Can you cast any int to an enum? How do you check it is valid?
- What is a [Flags] enum? How do you check and combine flags?
- How do you convert between an enum, a string and an int?
- How do you store an enum in SQL Server and send it to Angular?
- What is the difference between an enum and constants?

### [string vs StringBuilder, and immutability](../01-csharp/string-vs-stringbuilder-and-immutability.md)

- What is the difference between string and StringBuilder?
- Why is string immutable in .NET?
- What is string interning?
- How does == work for strings? Is it a value or reference comparison?
- Is string a value type or a reference type?
- When would you not use StringBuilder?
- Why should you never build SQL queries by joining strings?

### [String formatting, interpolation and parsing dates](../01-csharp/string-formatting-interpolation-and-parsing-dates.md)

- What are the ways to build a formatted string in C#? Which do you use?
- How does string interpolation work under the hood?
- How do you parse "03/04/2026" safely?
- What is the difference between DateTime and DateTimeOffset? What is DateTimeKind?
- Why does "dd/mm/yyyy" print the wrong value?
- When do you use InvariantCulture and when CurrentCulture?
- How do you send dates between Angular, Web API and SQL Server without time zone bugs?

### [Classes, objects, structs and records](../01-csharp/classes-objects-structs-and-records.md)

- What is the difference between a class and an object?
- What is the difference between a class and a struct?
- What is a record? Why would you use one?
- What is the difference between record, record struct and readonly record struct?
- What does the with expression do? Is it a deep copy?
- Should you use records as Entity Framework entities?
- Can a struct have a parameterless constructor? Can it have field initializers?
- What is a primary constructor in C# 12?

### [Encapsulation and properties (get, set, init, required)](../01-csharp/encapsulation-and-properties-get-set-init-required.md)

- What is encapsulation?
- What is the difference between a field and a property?
- What is an auto-implemented property?
- What is the difference between `private set`, a get-only property and `init`?
- What does the `required` keyword do?
- How do you make a class immutable on .NET Framework 4.6.1?
- What is the difference between encapsulation and abstraction?
- What should you never put in a property getter?

### [Abstraction](../01-csharp/abstraction.md)

- What is abstraction?
- How do you achieve abstraction in C#?
- What is the difference between abstraction and encapsulation?
- What is an abstract class? Can it have a constructor?
- What are the rules for abstract members?
- Give a real example of abstraction from your project.
- What is a leaky abstraction?

### [Inheritance, its types, sealed classes and base calls](../01-csharp/inheritance-its-types-sealed-classes-and-base-calls.md)

- What is inheritance, and why do we use it?
- What are the types of inheritance? Does C# support multiple inheritance?
- What is a sealed class? Why would you seal a class?
- In what order do constructors run in inheritance? Are constructors inherited?
- What does the `base` keyword do?
- Are private members inherited?
- When should you not use inheritance?
- Can a struct inherit from a class? Can a static class be inherited?

### [Polymorphism: overloading, overriding, hiding, early and late binding](../01-csharp/polymorphism-overloading-overriding-hiding-early-and-late-binding.md)

- What is polymorphism? What are its types?
- What is the difference between overloading and overriding?
- What makes two overloads different? Can you overload by return type?
- What is method hiding? How is `new` different from `override`?
- What is early binding and late binding?
- Can you override a static, private or non-virtual method?
- When overriding, can you change the access modifier or the return type?
- What happens when a parent constructor calls a virtual method?

### [Abstract class vs interface](../01-csharp/abstract-class-vs-interface.md)

- What is the difference between an abstract class and an interface?
- When do you choose an abstract class, and when an interface?
- What can an interface contain?
- What are default interface methods? Do they make interfaces the same as abstract classes?
- Can an abstract class implement an interface without writing all its members?
- What is explicit interface implementation, and when do you use it?
- A class implements two interfaces that both have `void Save()`. What happens?
- On .NET Framework 4.6.1, how do you add a method to an interface without breaking every class?

### [Constructors and destructors](../01-csharp/constructors-and-destructors.md)

- What is a constructor? What types of constructors does C# have?
- What is a static constructor? When does it run?
- What is a private constructor used for?
- What is constructor chaining?
- In what order do static constructors, field initializers and constructors run with inheritance?
- Does C# have a copy constructor?
- What is a destructor or finalizer? How is it different from `Dispose`?
- Why does the Dispose pattern have a `Dispose(bool disposing)` method?
- What are primary constructors in C# 12?
- Are constructors inherited? What happens if the parent has no parameterless constructor?

### [Access modifiers](../01-csharp/access-modifiers.md)

- What are the access modifiers in C#?
- What is the default access modifier of a class and of its members?
- What is the difference between `protected internal` and `private protected`?
- What is the difference between `internal` and `public`? How do unit tests reach `internal` code?
- Can a class be `private` or `protected`?
- Is `private` really private? Can one object read another object's private field?
- Can you change the access modifier when you override a method?
- What is the `file` access modifier?
- Can a child class use a parent's protected member through any object of the parent type?

### [Static, partial, nested and anonymous types](../01-csharp/static-partial-nested-and-anonymous-types.md)

- What is a static class? What are its rules?
- What is the difference between a static class and a singleton?
- What is the danger of a static field in an ASP.NET app?
- What is a partial class? What are its rules?
- What is a partial method?
- What is a nested class? When would you use one?
- What is an anonymous type? What are its limits?
- Anonymous type vs tuple vs record: when do you use each?

### [Extension methods](../01-csharp/extension-methods.md)

- What is an extension method? What are its rules?
- What happens if the type already has a method with the same name?
- Can an extension method access private members?
- Can you call an extension method on `null`?
- Are extension methods polymorphic? Can you override them?
- Where does .NET itself use extension methods?
- How do you unit test code that calls an extension method?
- What changed with extension members in C# 14?

### [Indexers](../01-csharp/indexers.md)

- What is an indexer in C#?
- What is the difference between an indexer and a property?
- Can you overload an indexer?
- Can an indexer be static?
- What happens when you read a key that is not there, with a dictionary indexer?
- What do `^1` and `1..3` mean inside square brackets?

### [Operator overloading](../01-csharp/operator-overloading.md)

- What is operator overloading?
- What are the rules for overloading operators?
- If you overload `==`, what else must you do?
- Why can an `==` overload crash with StackOverflowException?
- Are overloaded operators virtual? What does this print?
- What is the difference between implicit and explicit conversion operators?
- How does generic math use operators in .NET 7 and later?

### [const vs readonly vs static readonly](../01-csharp/const-vs-readonly-vs-static-readonly.md)

- What is the difference between const and readonly?
- Why can changing a public const in a library cause a bug?
- What is the difference between readonly and static readonly?
- If a List is readonly, can you add items to it?
- Where can you use const but not static readonly?
- Can you change a readonly field using reflection?

### [ref, out, in, params, optional and named arguments](../01-csharp/ref-out-in-params-optional-and-named-arguments.md)

- What is the difference between ref and out?
- If you pass an object without ref, can the method change it?
- What is the `in` keyword, and when would you use it?
- What are the rules for params?
- What are optional parameters, and what is their hidden problem?
- What are named arguments, and why use them?
- Where can you not use ref, out or in?

### [Nullable value types and nullable reference types](../01-csharp/nullable-value-types-and-nullable-reference-types.md)

- What is a nullable value type?
- What happens when you box a nullable value type?
- What does `null + 5` give with nullable ints? And `null > 5`?
- What are nullable reference types?
- What is the null-forgiving operator `!`?
- How do null columns in SQL Server map to C#?
- How do you handle a NullReferenceException in production?

### [var vs dynamic vs object; is, as, casting and pattern matching](../01-csharp/var-vs-dynamic-vs-object-is-as-casting-and-pattern-matching.md)

- What is the difference between var, object and dynamic?
- What are the rules for var?
- What is the difference between `is`, `as` and a cast?
- Why does this unboxing throw?
- What is pattern matching in C#?
- What is the difference between `x is null` and `x == null`?
- When is dynamic a bad choice, and when is it useful?
- What is the difference between `is`, `GetType()` and `typeof`?

### [Tuples and deconstruction](../01-csharp/tuples-and-deconstruction.md)

- What is the difference between Tuple and ValueTuple?
- Are tuple element names kept at run time?
- What is deconstruction?
- When should you use a tuple, and when a class or record?
- Can you use a value tuple inside an EF query?
- How do you swap two variables without a temp variable?
- Can tuples be used as dictionary keys? Are two tuples equal?

### [Exceptions: try, catch, finally, throw vs throw ex](../01-csharp/exceptions-try-catch-finally-throw-vs-throw-ex.md)

- What is the difference between `throw` and `throw ex`?
- Does finally always run?
- Why must specific catch blocks come before general ones?
- What is an exception filter?
- Should you catch `Exception`?
- What happens to exceptions in async code?
- What does this code print?
- Why should you not use exceptions for normal flow?

### [Custom exceptions and best practices](../01-csharp/custom-exceptions-and-best-practices.md)

- How do you create a custom exception, and when should you?
- Should a custom exception inherit from Exception or ApplicationException?
- How do you map exceptions to HTTP status codes in a Web API?
- What are the best practices for exception handling?
- Why does throwing `new Exception("...")` cause problems?
- Do you still need `[Serializable]` and the serialization constructor?
- Exceptions or a Result pattern for business errors?
- How do you handle exceptions in background jobs and queues?

### [Collections: List, Dictionary, HashSet](../01-csharp/collections-list-dictionary-hashset.md)

- What is the difference between an array and a List&lt;T&gt;?
- How does a Dictionary work inside?
- Why must you override GetHashCode when you override Equals?
- What is the difference between TryGetValue and ContainsKey followed by the indexer?
- When would you use a HashSet instead of a List?
- Can you change a List or Dictionary while you loop over it with foreach?
- Are List and Dictionary thread-safe?
- How do you make a Dictionary with case-insensitive string keys?

### [Collections: Stack, Queue, LinkedList, sorted and legacy collections](../01-csharp/collections-stack-queue-linkedlist-sorted-and-legacy-collections.md)

- What is the difference between a Stack and a Queue?
- What is the difference between ArrayList and List&lt;T&gt;?
- What is the difference between Hashtable and Dictionary?
- When would you use a LinkedList&lt;T&gt;?
- What is the difference between SortedList and SortedDictionary?
- What is a PriorityQueue in .NET?
- How would you build a queue using two stacks?

### [Concurrent and immutable collections](../01-csharp/concurrent-and-immutable-collections.md)

- What is ConcurrentDictionary, and when do you use it?
- Does GetOrAdd run the value factory only once?
- Is a Dictionary with a lock worse than a ConcurrentDictionary?
- Does using a concurrent collection make my code thread-safe?
- What is BlockingCollection, and what replaced it?
- What is the difference between a read-only collection and an immutable collection?
- Are immutable collections slow?
- What are frozen collections in .NET 8?
- When would you use ConcurrentBag?

### [Generics and constraints](../01-csharp/generics-and-constraints.md)

- What are generics, and why do we use them?
- What constraints can you put on a type parameter?
- What does the new() constraint do? Can it take parameters?
- How do generics work at run time in .NET?
- If a generic class has a static field, how many copies are there?
- Why can't I use == to compare two values of type T?
- Is a generic repository a good idea?
- What is generic math in .NET 7?

### [Covariance and contravariance](../01-csharp/covariance-and-contravariance.md)

- What are covariance and contravariance?
- Why can you pass a List&lt;Manager&gt; to IEnumerable&lt;Employee&gt; but not to List&lt;Employee&gt;?
- What do the in and out keywords mean on a generic type parameter?
- Give a real example of contravariance in .NET.
- What is array covariance, and why is it a problem?
- Why can't IEnumerable&lt;int&gt; be used as IEnumerable&lt;object&gt;?
- Is Task&lt;T&gt; covariant?
- What are covariant return types in C# 9?

### [Delegates, Func, Action, Predicate and lambdas](../01-csharp/delegates-func-action-predicate-and-lambdas.md)

- What is a delegate?
- What is the difference between Func, Action and Predicate?
- What is a multicast delegate?
- What is the difference between a lambda, an anonymous method and a local function?
- What is a closure? What does this code print?
- What is the difference between Func&lt;T, bool&gt; and Expression&lt;Func&lt;T, bool&gt;&gt;?
- When would you use a delegate instead of an interface?
- What is the difference between a delegate and an event?
- Can you call a delegate asynchronously with BeginInvoke?

### [Events](../01-csharp/events.md)

- What is an event in C#?
- What is the difference between an event and a delegate?
- Why do event handlers take object sender and EventArgs e?
- How do you raise an event safely?
- How can events cause a memory leak?
- Why does unsubscribing a lambda not work?
- What happens if one event handler throws an exception?
- Can an event handler be async?
- When would you use C# events in a web API, and when not?

### [IEnumerable vs IEnumerator vs IQueryable, and yield return](../01-csharp/ienumerable-vs-ienumerator-vs-iqueryable-and-yield-return.md)

- What is the difference between IEnumerable and IEnumerator?
- What is the difference between IEnumerable and IQueryable?
- What does yield return do?
- When does the code inside an iterator method run? What does this print?
- What is the "multiple enumeration" problem?
- Which return type should a method use: IEnumerable, List, or IReadOnlyList?
- What is IAsyncEnumerable?
- How can foreach work on a type that does not implement IEnumerable?
- What is the difference between IEnumerable, ICollection and IList?

### [LINQ: deferred execution and common operators](../01-csharp/linq-deferred-execution-and-common-operators.md)

- What is deferred execution in LINQ?
- Which LINQ operators run immediately?
- What is the difference between First, FirstOrDefault, Single and SingleOrDefault?
- Which is better: Any() or Count() > 0?
- What is the difference between Select and SelectMany?
- How does GroupBy work? How is it different from ToLookup?
- Why does Distinct not remove duplicate objects, and how do you fix it?
- What is the difference between query syntax and method syntax?
- What is the difference between OrderBy twice and OrderBy then ThenBy?
- How do you page results with Skip and Take?

### [async and await, Task, ValueTask, Task vs Thread](../01-csharp/async-and-await-task-valuetask-task-vs-thread.md)

- What do async and await do?
- Does async/await create a new thread?
- What is the difference between a Task and a Thread?
- What is the difference between Task.Run and an async method?
- What is ValueTask, and when should you use it?
- What is the difference between Task.WhenAll and Task.WaitAll?
- What happens to an exception inside an async method?
- Should you return the Task directly or use async/await?
- What is `IAsyncEnumerable<T>` and `await foreach`?

### [Async pitfalls: deadlocks, async void, ConfigureAwait, cancellation](../01-csharp/async-pitfalls-deadlocks-async-void-configureawait-cancellation.md)

- Why does calling .Result on a task cause a deadlock?
- ASP.NET Core has no deadlock. So is .Result fine there?
- What does ConfigureAwait(false) do, and when do you use it?
- Why is async void dangerous? When is it allowed?
- How does cancellation work in .NET?
- You must call an async method from sync code. What do you do?
- What is wrong with fire-and-forget in a web app?
- Is it safe to await in a loop?

### [Threads, ThreadPool, lock, race conditions and deadlocks](../01-csharp/threads-threadpool-lock-race-conditions-and-deadlocks.md)

- What is the difference between a process and a thread?
- What is the ThreadPool, and why use it?
- What is the difference between a foreground and a background thread?
- What is a race condition, and how do you fix it?
- What does lock do, and what object should you lock on?
- What is the difference between lock, Mutex, Semaphore and SemaphoreSlim?
- What is a deadlock? How do you prevent one?
- What do Interlocked and volatile do?
- Why can't you use await inside a lock?

### [Parallel class and PLINQ](../01-csharp/parallel-class-and-plinq.md)

- What is the Parallel class, and when do you use it?
- What is PLINQ? Does it keep the order of results?
- What is the difference between Parallel.ForEach and Task.WhenAll?
- What happens if you pass an async lambda to Parallel.ForEach?
- How do you control how many threads a Parallel loop uses?
- How are exceptions handled in Parallel loops?
- How do you make shared data safe inside a Parallel loop?
- Should you use Parallel.ForEach inside an ASP.NET request?
- What is the difference between Break and Stop in a Parallel loop?

### [IDisposable, using, Dispose vs Finalize](../01-csharp/idisposable-using-dispose-vs-finalize.md)

- Why do we need IDisposable if .NET has a garbage collector?
- What does the using statement do?
- What is the difference between Dispose and Finalize?
- Explain the Dispose(bool) pattern. Why call GC.SuppressFinalize?
- What is SafeHandle, and why use it?
- Who disposes objects created by the DI container?
- Is it correct to create HttpClient inside a using block for every call?
- What is IAsyncDisposable?
- What is the difference between Close and Dispose?

### [Reflection and attributes](../01-csharp/reflection-and-attributes.md)

- What is reflection, and where is it used?
- What is the difference between typeof, GetType() and Type.GetType()?
- Why is reflection slow, and how do you make it faster?
- What is an attribute? How do you create a custom one?
- What does AttributeUsage control?
- How do ASP.NET attributes like [Authorize] or [HttpGet] work?
- Can reflection read private members? Is that a problem?
- What problems does reflection cause with trimming and Native AOT?
- How do you create an object and call a method using reflection?

### [Serialization: System.Text.Json, Newtonsoft.Json, XML](../01-csharp/serialization-system-text-json-newtonsoft-json-xml.md)

- What is serialization, and where do you use it?
- What are the main differences between System.Text.Json and Newtonsoft.Json?
- Why are some properties null after deserialization?
- You get "A possible object cycle was detected". What is it and how do you fix it?
- How do you send enums as strings instead of numbers?
- When do you write a custom JsonConverter?
- What is the difference between XmlSerializer and DataContractSerializer?
- Why are BinaryFormatter and Newtonsoft's TypeNameHandling dangerous?
- How do you make System.Text.Json faster?

### [Regular expressions](../01-csharp/regular-expressions.md)

- What is a regular expression? When do you use one?
- What is the difference between IsMatch, Match and Matches?
- Write a regex for a 10-digit Indian mobile number.
- What is the difference between greedy and lazy quantifiers?
- What are groups, named groups and backreferences?
- How do you make regex fast in .NET?
- What is ReDoS, and how do you prevent it?
- Should you validate email addresses with a regex?
- What is a lookahead? Write a password rule with it.

### [Span and Memory in plain words](../01-csharp/span-and-memory-in-plain-words.md)

- What is Span of T, and why was it added?
- What is the difference between Span and Memory?
- Why can't you use Span in an async method or as a class field?
- What does stackalloc do, and when is it safe?
- How is ReadOnlySpan of char better than Substring?
- Can you use Span in a .NET Framework 4.6.1 project?
- When should you not use Span?

### [Modern C# in one place](../01-csharp/modern-csharp-in-one-place.md)

- What are top-level statements, and what does the compiler do with them?
- What is the difference between global usings and implicit usings?
- Why use file-scoped namespaces?
- What are primary constructors, and how are they different in a class and in a record?
- What are collection expressions, and what does the spread do?
- Which C# version goes with which .NET version? Can you use C# 12 on .NET Framework 4.6.1?
- What is new in C# 13 and C# 14 that you would use?
- How would you bring modern C# style into an old codebase?

## Part 2. .NET runtime and platform

### [The .NET family](../02-dotnet-runtime/the-dotnet-family.md)

- What is the difference between .NET Framework and .NET Core (or .NET 5 and later)?
- What is .NET Standard, and is it still needed?
- Why is there no .NET 4? Why did .NET Core become .NET 5?
- What are Mono, Xamarin and MAUI?
- Your project is on .NET Framework 4.6.1. What would you suggest?
- Which .NET versions are supported right now?

### [CLR, CTS, CLS, IL, JIT and AOT](../02-dotnet-runtime/clr-cts-cls-il-jit-and-aot.md)

- What happens when you run a C# program, from code to output?
- What is the CLR, and what does it do?
- What is the difference between CTS and CLS?
- What is IL, and why not compile C# straight to machine code?
- What is the JIT? What types of JIT are there?
- What is the difference between JIT, ReadyToRun and Native AOT?
- What is tiered compilation?

### [Managed vs unmanaged code, P/Invoke](../02-dotnet-runtime/managed-vs-unmanaged-code-p-invoke.md)

- What is the difference between managed and unmanaged code?
- What is P/Invoke, and how do you use it?
- How do you release unmanaged resources correctly?
- What is marshaling?
- What is COM interop? Why do Excel processes stay open?
- What causes BadImageFormatException with native DLLs?
- What is the difference between DllImport and LibraryImport?

### [Garbage collection](../02-dotnet-runtime/garbage-collection.md)

- How does the garbage collector work?
- What are generations, and why does .NET use them?
- What is the large object heap (LOH), and what problems can it cause?
- What is the difference between workstation GC and server GC?
- What is the difference between Dispose and Finalize?
- Should you call GC.Collect()?
- When is an object eligible for garbage collection?
- Are value types always stored on the stack?
- How do you reduce GC pressure in a busy API?
- What is a weak reference?

### [Memory leaks in .NET and how to find them](../02-dotnet-runtime/memory-leaks-in-dotnet-and-how-to-find-them.md)

- Can a .NET application have a memory leak if it has a garbage collector?
- What are the common causes of memory leaks in .NET?
- How would you find a memory leak in production?
- How does an event handler cause a memory leak, and how do you fix it?
- What is the difference between a memory leak and high memory usage?
- How can a cache cause a memory leak?
- Why is creating a new HttpClient per request a problem?

### [Assemblies, manifest, strong names, GAC and versioning](../02-dotnet-runtime/assemblies-manifest-strong-names-gac-and-versioning.md)

- What is an assembly, and what is inside it?
- What is the manifest?
- What is a strong name? Is it a security feature?
- What is the GAC? Does .NET Core have one?
- What is the difference between AssemblyVersion, FileVersion and InformationalVersion?
- How do you fix "Could not load file or assembly ... manifest definition does not match"?
- What is DLL Hell, and how did .NET solve it?
- What is the difference between Assembly.Load, LoadFrom and LoadFile?

### [NuGet, .csproj styles and MSBuild](../02-dotnet-runtime/nuget-csproj-styles-and-msbuild.md)

- What is NuGet, and what is inside a package?
- What is the difference between packages.config and PackageReference?
- What is the difference between an old-style and an SDK-style .csproj?
- What is MSBuild? What are properties, items, targets and tasks?
- What are Directory.Build.props and Central Package Management?
- How do you use private NuGet packages in an Azure DevOps pipeline?
- How do you handle package version conflicts and repeatable builds?

### [App domains vs AssemblyLoadContext](../02-dotnet-runtime/app-domains-vs-assemblyloadcontext.md)

- What is an AppDomain?
- Why does changing web.config restart an ASP.NET application?
- Does .NET Core support AppDomains? What replaces them?
- What is AssemblyLoadContext, and when do you use it?
- How do you unload an assembly in .NET Framework and in .NET Core?
- Why do you get "cannot cast IPlugin to IPlugin" in a plugin system?
- How do you safely run untrusted or unstable code in modern .NET?

### [Support lifecycle: LTS, STS and end-of-support dates](../02-dotnet-runtime/support-lifecycle-lts-sts-and-end-of-support-dates.md)

- What is the difference between LTS and STS?
- Which .NET version would you choose for a new project today?
- What happens when a .NET version reaches end of support?
- How do you keep a .NET app supported between major versions?
- Is .NET Framework 4.6.1 still supported?
- How would you plan .NET upgrades for a team with many services?
- How do Angular versions and support work, compared to .NET?
- What is the difference between framework-dependent and self-contained deployment?

## Part 3. Classic .NET Framework 4.x

### [MVC 5 request lifecycle](../03-classic-dotnet-framework/mvc5-request-lifecycle.md)

- Explain the ASP.NET MVC 5 request lifecycle.
- What does `UrlRoutingModule` do?
- What is the difference between an HTTP module and an HTTP handler?
- In what order do filters run, and where does model binding fit?
- What does the controller factory do, and why would you replace it?
- What happens after the action returns `View()`?
- A URL returns 404. How do you find the step that failed?
- Where is Session available in the lifecycle?
- When do you use an HTTP module, a filter or a base controller?
- How is the ASP.NET Core pipeline different from the MVC 5 lifecycle?

### [Routing in MVC 5](../03-classic-dotnet-framework/routing-in-mvc-5.md)

- What is routing, and how does it work in MVC 5?
- What is the difference between convention-based and attribute routing?
- Why does the order of routes matter?
- What are route constraints? Give examples.
- What does `IgnoreRoute("{resource}.axd/{*pathInfo}")` do?
- How does MVC generate URLs, and why use helpers instead of hard-coded links?
- How is MVC 5 routing different from Web API 2 and ASP.NET Core routing?
- Two controllers have the same name in different namespaces. What happens?

### [Controllers, action results, NonAction and child actions](../03-classic-dotnet-framework/controllers-action-results-nonaction-and-child-actions.md)

- What is an action method? Which methods become actions?
- What types of action results do you know?
- Should an action return `ActionResult` or `ViewResult`?
- What is `[NonAction]`, and when do you use it?
- What is a child action? How is it different from a partial view?
- Why does `Json()` need `JsonRequestBehavior.AllowGet` in MVC 5?
- What is the difference between `View()`, `Redirect()` and `RedirectToAction()`?
- How do you create a custom action result?

### [Razor syntax and HTML helpers](../03-classic-dotnet-framework/razor-syntax-and-html-helpers.md)

- What is Razor? How is it different from the WebForms (ASPX) view engine?
- How does Razor protect against XSS? When do you use `Html.Raw`?
- What is the difference between `@{ }`, `@( )`, `@:` and `<text>`?
- What is the difference between `Html.TextBox` and `Html.TextBoxFor`?
- What is the difference between `EditorFor`, `DisplayFor` and `TextBoxFor`?
- Why does `CheckBoxFor` write a hidden input too?
- How do you create a custom HTML helper?
- What is the difference between HTML helpers and tag helpers?

### [Layouts, sections, partial views and _ViewStart](../03-classic-dotnet-framework/layouts-sections-partial-views-and-viewstart.md)

- What is a layout page? What does `RenderBody` do?
- What is `_ViewStart.cshtml`?
- What are sections? What happens if a section is missing?
- What is the difference between `Html.Partial` and `Html.RenderPartial`?
- When do you use a partial view, a child action or a layout?
- How do sections work with nested layouts?
- How do you return a partial view for an AJAX call?

### [ViewData, ViewBag, TempData and view models](../03-classic-dotnet-framework/viewdata-viewbag-tempdata-and-view-models.md)

- What is the difference between ViewData, ViewBag and TempData?
- Why is the ViewBag value empty after `RedirectToAction`?
- How exactly does TempData decide when to delete a value? What are `Keep` and `Peek`?
- Where is TempData stored?
- Why do we use view models instead of ViewBag or EF entities?
- How do you pass data from a view to the layout?
- What is the difference between Session and TempData?

### [Model binding and validation in MVC 5](../03-classic-dotnet-framework/model-binding-and-validation-in-mvc-5.md)

- What is model binding, and how does it work in MVC 5?
- How do you bind a list or a collection from a form?
- What is overposting, and how do you prevent it?
- What is ModelState? What does `ModelState.IsValid` check?
- How does client-side validation work? Do we still need server-side validation?
- How do you write a custom validation attribute?
- What is remote validation?
- What is the difference between validation attributes and `IValidatableObject`?
- How do you write a custom model binder?

### [Filters in MVC 5](../03-classic-dotnet-framework/filters-in-mvc-5.md)

- What are filters in MVC? What types are there?
- In what order do filters run?
- How do you stop a request inside a filter?
- How do you write a custom authorization filter?
- Why is `[HandleError]` not showing my error page?
- How do you skip a global filter for one action?
- How do you use dependency injection inside a filter?
- What is the difference between a filter and an HTTP module (or middleware)?

### [Areas](../03-classic-dotnet-framework/areas.md)

- What are areas in MVC, and why do we use them?
- How do you create and register an area in MVC 5?
- How do you generate a link to a controller in another area?
- Why do you get "Multiple types were found that match the controller named 'Home'"?
- Where does MVC look for views in an area?
- How do you secure a whole area?
- How are areas different in ASP.NET Core?

### [Bundling and minification](../03-classic-dotnet-framework/bundling-and-minification.md)

- What are bundling and minification, and why do we use them?
- How do you set up bundling in MVC 5?
- Why does bundling not happen on my machine?
- How does cache busting work with bundles?
- Why do images in my CSS break after bundling?
- How do you use a CDN with bundles?
- How is bundling done in ASP.NET Core and Angular?
- Is bundling still needed with HTTP/2?

### [Authentication and authorization in MVC 5](../03-classic-dotnet-framework/authentication-and-authorization-in-mvc-5.md)

- What is the difference between authentication and authorization?
- How does forms authentication work?
- How do `[Authorize]`, `[AllowAnonymous]` and roles work together?
- What is ASP.NET Identity, and how is it different from Membership?
- A logged-in user without the role is sent to the login page. Why, and how do you fix it?
- What is CSRF, and how does MVC 5 stop it?
- How would you add single sign-on with Microsoft Entra ID (Azure AD) to an MVC 5 app?
- How do you keep the authentication cookie safe?
- How do you write a custom authorization attribute?

### [Error handling and custom error pages](../03-classic-dotnet-framework/error-handling-and-custom-error-pages.md)

- How do you handle errors globally in ASP.NET MVC 5?
- What are the limits of `[HandleError]`?
- What is the difference between `customErrors` and `httpErrors`?
- How do you show a custom 404 page in MVC 5?
- What does `Application_Error` do, and what must you be careful about?
- How do you avoid showing stack traces to users?
- How is error handling different in ASP.NET Core?

### [Output caching](../03-classic-dotnet-framework/output-caching.md)

- What is output caching, and when do you use it?
- What do `VaryByParam`, `VaryByHeader` and `VaryByCustom` do?
- What happens if you output-cache a page that shows the user's name?
- What is donut caching and donut hole caching?
- How do you clear the output cache when data changes?
- How does output caching work on a web farm or in Azure App Service with many instances?
- How is caching different in ASP.NET Core?

### [Dependency injection in MVC 5: Unity, Autofac, Ninject](../03-classic-dotnet-framework/dependency-injection-in-mvc-5-unity-autofac-ninject.md)

- How do you do dependency injection in ASP.NET MVC 5?
- You get "No parameterless constructor defined for this object." What is wrong?
- Why does Web API 2 need its own resolver?
- Which lifetime should `DbContext` have in an MVC 5 app, and why?
- Unity vs Autofac vs Ninject: which would you pick, and why?
- How do you inject services into a filter attribute?
- Can you use the Microsoft.Extensions.DependencyInjection container in MVC 5?

### [Global.asax and application events](../03-classic-dotnet-framework/global-asax-and-application-events.md)

- What is Global.asax, and what is it used for?
- When does `Application_Start` run? Does it run when IIS starts?
- What is the order of events in a request?
- What is the difference between Global.asax and an HTTP module?
- Why is `Session_End` not firing?
- Is it safe to keep data in fields of the `MvcApplication` class?
- How do you run background work from a classic ASP.NET app?

### [Web API vs MVC controller, routing and HTTP verbs](../03-classic-dotnet-framework/web-api-vs-mvc-controller-routing-and-http-verbs.md)

- What is the difference between an MVC controller and a Web API controller?
- How does Web API choose which action to run?
- What is attribute routing, and why use it?
- What is the difference between PUT, PATCH and POST?
- How does parameter binding work in Web API 2?
- Why do PUT and DELETE requests give 405 on IIS?
- How did this change in ASP.NET Core?

### [HttpResponseMessage vs IHttpActionResult](../03-classic-dotnet-framework/httpresponsemessage-vs-ihttpactionresult.md)

- What is the difference between `HttpResponseMessage` and `IHttpActionResult`?
- What can a Web API 2 action return, and what status code does each give?
- How do you unit test an action that returns `IHttpActionResult`?
- When would you still use `HttpResponseMessage` in Web API 2?
- How do you return 201 Created correctly?
- What is the equivalent in ASP.NET Core?

### [Content negotiation and media type formatters](../03-classic-dotnet-framework/content-negotiation-and-media-type-formatters.md)

- What is content negotiation in Web API?
- Why does my Web API return XML in Chrome but JSON in Postman or Angular?
- What is a media type formatter, and how do you write a custom one?
- How do you return camelCase JSON from Web API 2?
- What happens when the client asks for a format the server cannot produce?
- Why is my `[FromBody]` parameter null in a POST?
- How is this different in ASP.NET Core?

### [Exception filters and global error handling](../03-classic-dotnet-framework/exception-filters-and-global-error-handling.md)

- How do you handle exceptions globally in ASP.NET Web API 2?
- What is the difference between an exception filter and `IExceptionHandler`?
- What is `HttpResponseException`, and do exception filters catch it?
- How do you return one consistent error format from the whole API?
- How do you stop stack traces from going to clients?
- Where would you put a try/catch, if you have global handling?
- How does this work in ASP.NET Core?

### [Authentication in Web API 2](../03-classic-dotnet-framework/authentication-in-web-api-2.md)

- What is the difference between authentication and authorization?
- How do you secure a Web API 2 service? Which options do you know?
- How does token-based authentication with OWIN work in Web API 2?
- What is a JWT, and how do you validate it in Web API 2?
- What is IAuthenticationFilter in Web API 2? How is it different from a message handler?
- Why does [Authorize] not work on my ApiController?
- How do you call a secured Web API 2 from Angular?

### [HttpClient and CORS in Web API 2](../03-classic-dotnet-framework/httpclient-and-cors-in-web-api-2.md)

- Why should we not create a new HttpClient for every request?
- Is HttpClient thread-safe? What should not be changed on a shared client?
- What is a deadlock with HttpClient in classic ASP.NET, and how do you avoid it?
- What is CORS, and why does Postman work when the browser fails?
- What is a preflight request?
- How do you enable CORS in Web API 2? Can you use "*"?
- You get "The 'Access-Control-Allow-Origin' header contains multiple values". What happened?

### [Page lifecycle and events](../03-classic-dotnet-framework/page-lifecycle-and-events.md)

- Explain the ASP.NET page lifecycle.
- Which event would you use to set the master page or theme from code?
- Where should you create dynamic controls, and why?
- What is IsPostBack, and why do we check it?
- In what order do the master page and the content page events run?
- What is the difference between Render and Unload? Can you write to Response in Unload?
- How do you run async work in a WebForms page?

### [ViewState, postback, server controls and validators](../03-classic-dotnet-framework/viewstate-postback-server-controls-and-validators.md)

- What is ViewState? Where is it stored, and is it secure?
- What is the difference between ViewState and ControlState?
- If I turn ViewState off, does a TextBox keep its value after postback?
- What is a postback? How does a LinkButton cause one?
- Name the validation controls. Which one fails on an empty field?
- Do validators run on the client or the server? Why check Page.IsValid?
- What is ValidationGroup?
- What error do you get with validators in a new .NET 4.5 site, and how do you fix it?
- GridView, Repeater, DataList and ListView: when do you use which?

### [State management in WebForms](../03-classic-dotnet-framework/state-management-in-webforms.md)

- What state management options does ASP.NET WebForms give?
- Explain the session modes. Which would you use in a web farm?
- When does Session_End fire?
- What is the difference between Session.Abandon(), Session.Clear() and Session.Remove()?
- What is a cookieless session, and why is it risky?
- What is the difference between Application state and Cache?
- Why do two requests from the same user run one after the other?
- How do you keep users logged in when you move a WebForms app to Azure App Service with many instances?

### [Server.Transfer vs Response.Redirect, cross-page posting](../03-classic-dotnet-framework/server-transfer-vs-response-redirect-cross-page-posting.md)

- What is the difference between Server.Transfer and Response.Redirect?
- Why does Response.Redirect throw a ThreadAbortException?
- What is cross-page posting? How does the target page read the values?
- Is Server.Transfer a security risk?
- What is the difference between a 301 and a 302 redirect?
- What is the Post-Redirect-Get pattern, and why use it?
- How do you pass data between pages in WebForms?

### [Master pages, user controls and themes](../03-classic-dotnet-framework/master-pages-user-controls-and-themes.md)

- What is a master page, and how does it work with a content page?
- How do you access a master page's controls or properties from a content page?
- What is the event order between a master page and a content page?
- What is the difference between a user control and a custom control?
- How does a user control talk to its parent page?
- What are themes and skins? What is the difference between Theme and StyleSheetTheme?
- How would you move master pages and user controls to MVC or Angular?

### [SOAP, WSDL, UDDI and ASMX web services](../03-classic-dotnet-framework/soap-wsdl-uddi-and-asmx-web-services.md)

- What is a web service? How is it different from a website?
- What is SOAP? What are the parts of a SOAP message?
- What is WSDL, and what does it contain?
- What is UDDI? Is it still used?
- How do you create an ASMX web service? What attributes does it use?
- Can you overload methods in an ASMX web service?
- What is the difference between ASMX and WCF?
- What is the difference between SOAP and REST?

### [WCF basics: address, binding, contract](../03-classic-dotnet-framework/wcf-basics-address-binding-contract.md)

- What is WCF, and what are its ABCs?
- What is the difference between BasicHttpBinding, WSHttpBinding and NetTcpBinding?
- What are the ways to host a WCF service?
- What is a DataContract? How is it different from Serializable?
- How do you handle errors in WCF?
- Why should you not use a WCF client inside a using block?
- What is the mex endpoint? Why can a client not add a service reference?
- You get "The maximum message size quota for incoming messages (65536) has been exceeded". What do you do?

### [WCF contracts, instance modes, concurrency and transactions](../03-classic-dotnet-framework/wcf-contracts-instance-modes-concurrency-and-transactions.md)

- What are the contracts in WCF?
- What are the instance modes, and which is the default?
- What is ConcurrencyMode, and when do you use Multiple?
- How do transactions work in WCF?
- What is a one-way operation?
- How do you handle errors in a WCF service?
- What is WCF throttling?
- How do you version a data contract without breaking old clients?

### [WCF vs Web API vs gRPC](../03-classic-dotnet-framework/wcf-vs-web-api-vs-grpc.md)

- What is the difference between WCF and Web API?
- What is gRPC, and why is it fast?
- Can Angular call a gRPC service directly?
- How would you move a WCF service to modern .NET?
- When would you pick gRPC over REST?
- What is the difference between SOAP and REST?
- How does a .NET 8 app call an old WCF service?

### [web.config, machine.config and config transforms](../03-classic-dotnet-framework/web-config-machine-config-and-config-transforms.md)

- What is the difference between web.config and machine.config?
- What happens when you change web.config on a live server?
- What are config transforms, and when do they run?
- How do you keep secrets out of web.config?
- What is a binding redirect?
- What is the difference between system.web and system.webServer?
- How does configuration work in ASP.NET Core instead?

### [IIS: app pools, pipelines, modules and handlers](../03-classic-dotnet-framework/iis-app-pools-pipelines-modules-and-handlers.md)

- What is an application pool, and why use separate ones?
- What is the difference between Classic and Integrated pipeline mode?
- What is the difference between an HTTP module and an HTTP handler?
- What is app pool recycling, and why is the first request slow after it?
- What is a web garden, and what is a web farm?
- How does ASP.NET Core run on IIS?
- How do you find why an IIS app is slow or failing?

### [Deploying to IIS](../03-classic-dotnet-framework/deploying-to-iis.md)

- Walk me through how you deploy a .NET app to IIS.
- What is Web Deploy?
- How do you deploy with no downtime?
- Why do files get locked during deployment, and what is app_offline.htm?
- How do you roll back a bad deployment?
- What do you need to host ASP.NET Core on IIS?
- How do you handle settings for each environment during deployment?

### [Windows services and scheduled jobs](../03-classic-dotnet-framework/windows-services-and-scheduled-jobs.md)

- What is a Windows service, and how is it different from a console app?
- Why should you not run scheduled jobs inside an IIS web app?
- How do you stop a job from running twice at the same time?
- Have you used Hangfire or Quartz.NET? How do they differ?
- How would you run the same nightly job on Azure?
- What is the Worker Service template in modern .NET?
- Which account should a Windows service run as?

### [Logging in classic apps: log4net, NLog, Serilog](../03-classic-dotnet-framework/logging-in-classic-apps-log4net-nlog-serilog.md)

- Which logging library did you use, and why?
- What is structured logging?
- What are log levels, and what do you log at each?
- How do you trace one request across many log lines?
- What should you never write to logs?
- How do you log unhandled exceptions in an MVC 5 or Web API 2 app?
- Can logging slow down the app?

### [WinForms and WPF in brief](../03-classic-dotnet-framework/winforms-and-wpf-in-brief.md)

- What is the difference between WinForms and WPF?
- Why does a desktop window freeze, and how do you fix it?
- What does "Cross-thread operation not valid" mean?
- What is MVVM?
- What are the binding modes in WPF?
- What is a dependency property?
- Can WinForms and WPF apps run on modern .NET and on Linux?

## Part 4. Moving to modern .NET

### [Why teams move to modern .NET](../04-moving-to-modern-dotnet/why-teams-move-to-modern-dotnet.md)

- Why would a team move from .NET Framework to modern .NET?
- Is .NET Framework still supported?
- What is the real risk of staying on 4.6.1?
- How would you convince management to fund a migration?
- When would you not migrate?
- What do you gain on Azure after moving to modern .NET?
- Which .NET version would you target for a migration today?
- Is moving to modern .NET only a framework change?

### [First safe step: 4.6.1 to 4.8](../04-moving-to-modern-dotnet/first-safe-step-4-6-1-to-4-8.md)

- Why move to 4.8 first, instead of going straight to .NET 10?
- What is an in-place update in .NET Framework?
- What steps do you follow to move an MVC 5 app from 4.6.1 to 4.8?
- What does `httpRuntime targetFramework` do?
- What is the difference between runtime changes and retargeting changes?
- Should you pick 4.8 or 4.8.1?
- What happens to NuGet packages when you retarget?
- How do you deploy this change safely?

### [What does not move as is](../04-moving-to-modern-dotnet/what-does-not-move-as-is.md)

- Which parts of a .NET Framework app cannot move to modern .NET as is?
- What do you replace WebForms with?
- What happens to WCF services?
- What replaces `HttpContext.Current`, `Global.asax` and HTTP modules?
- What replaces AppDomains and .NET Remoting?
- What happens to Windows-only code when you move to Linux?
- Why is `BinaryFormatter` a problem?
- How do you find all these blockers early?

### [Migration strategies: rewrite, side by side, strangler fig](../04-moving-to-modern-dotnet/migration-strategies-rewrite-side-by-side-strangler-fig.md)

- What strategies can you use to move a .NET Framework app to modern .NET?
- What is the strangler fig pattern?
- How would you build a strangler fig for MVC 5 to ASP.NET Core?
- Why are big-bang rewrites risky, and when is a rewrite right?
- How do the old and new apps share login and session?
- How do you handle the database when two apps run side by side?
- How do you choose which part to move first?
- How do you roll back a moved route?

### [.NET Standard and multi-targeting](../04-moving-to-modern-dotnet/dotnet-standard-and-multi-targeting.md)

- What is .NET Standard?
- Which .NET Standard version should a shared library target?
- What is multi-targeting, and when do you use it instead of .NET Standard?
- How do you write different code for different targets?
- Why does .NET Framework 4.6.1 have problems with .NET Standard 2.0?
- Is .NET Standard still useful after .NET 5?
- Can you multi-target an ASP.NET MVC 5 web project?
- Can a .NET Framework project use a library built for .NET 10?

### [Upgrade tools and a step-by-step checklist](../04-moving-to-modern-dotnet/upgrade-tools-and-a-step-by-step-checklist.md)

- Which tools help you upgrade a .NET Framework app?
- What can an upgrade tool do, and what can it not do?
- Walk me through your step-by-step plan for a migration.
- In what order do you upgrade the projects?
- How do you make sure the app behaves the same after the move?
- What do you do with a NuGet package that has no modern .NET version?
- How does the Azure DevOps pipeline change?
- How do you estimate a migration?
- Would you use AI tools for the migration?

### [MVC 5 to ASP.NET Core MVC](../04-moving-to-modern-dotnet/mvc-5-to-aspdotnet-core-mvc.md)

- What are the main differences between ASP.NET MVC 5 and ASP.NET Core MVC?
- How would you migrate a large MVC 5 application to ASP.NET Core?
- Where do Global.asax, RouteConfig, FilterConfig and BundleConfig go in ASP.NET Core?
- What replaces child actions and Html.Action in ASP.NET Core?
- Your old service classes use HttpContext.Current. What do you do in ASP.NET Core?
- What replaces HTTP modules and HTTP handlers?
- What broke after you moved to ASP.NET Core that you did not expect?
- How do you move authentication from MVC 5 to ASP.NET Core?

### [Web API 2 to ASP.NET Core Web API](../04-moving-to-modern-dotnet/web-api-2-to-aspdotnet-core-web-api.md)

- What are the main changes when you move a Web API 2 controller to ASP.NET Core?
- What does the [ApiController] attribute do?
- How do message handlers in Web API 2 map to ASP.NET Core?
- How did global error handling change?
- Our Angular app broke after the API moved. The data shows as undefined. Why?
- How did you move authentication from Web API 2?
- Should you use controllers or minimal APIs after the move?
- How do you make sure the new API is the same as the old one?

### [EF6 to EF Core](../04-moving-to-modern-dotnet/ef6-to-ef-core.md)

- What are the main differences between EF6 and EF Core?
- How would you migrate from EF6 to EF Core?
- Our app used EDMX Database First. What do we do in EF Core?
- After the move, navigation properties are null. Why?
- A query worked before the move but throws in EF Core. Why?
- How do you handle existing EF6 migrations and the live database?
- After upgrading, the app cannot connect to SQL Server. The error is about a certificate. Why?
- Which EF Core features would you use after the move?

### [web.config to appsettings.json and options](../04-moving-to-modern-dotnet/web-config-to-appsettings-json-and-options.md)

- How is configuration in ASP.NET Core different from web.config?
- If the same key is in appsettings.json and an environment variable, which one wins?
- What is the options pattern, and why use it instead of IConfiguration?
- What is the difference between IOptions, IOptionsSnapshot and IOptionsMonitor?
- How do you keep secrets like passwords out of source control?
- How do you replace web.config transforms for each environment?
- How do you make the app fail fast when a setting is missing?
- Is web.config still used in ASP.NET Core?

## Part 5. ASP.NET Core

### [Program.cs, the host and WebApplication](../05-aspnet-core/program-cs-the-host-and-webapplication.md)

- What happens in Program.cs in ASP.NET Core 6 and later?
- What is the host, and what is the difference between the generic host and the web host?
- What does CreateBuilder set up by default?
- What happened to Startup.cs? Can you still use it?
- What is Kestrel, and why do we still use IIS or a proxy in front of it?
- How is start-up in ASP.NET Core different from Global.asax in .NET Framework?
- How do you run code when the app starts or stops?
- Why do integration tests need `public partial class Program`?

### [Middleware pipeline](../05-aspnet-core/middleware-pipeline.md)

- What is middleware in ASP.NET Core?
- What is the difference between Use, Run and Map?
- Why does middleware order matter? Give an example.
- How do you write custom middleware?
- What is short-circuiting?
- What do UseRouting and UseEndpoints do?
- How is middleware different from an HTTP module in .NET Framework?

### [Dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md)

- What is dependency injection, and why do we use it?
- What is the difference between AddSingleton, AddScoped and AddTransient?
- What happens if a singleton depends on a scoped service?
- Which lifetime should DbContext have?
- How did you do dependency injection in .NET Framework?
- What are the types of dependency injection?
- How do you register several implementations of one interface?

### [Configuration and the options pattern](../05-aspnet-core/configuration-and-the-options-pattern.md)

- How does configuration work in ASP.NET Core?
- What is the options pattern, and why use it?
- What is the difference between IOptions, IOptionsSnapshot and IOptionsMonitor?
- How do you keep secrets like passwords and connection strings safe?
- How do you handle different settings for Dev, QA and Production?
- How do you validate configuration?
- How did configuration work in .NET Framework, and how did you manage it per environment?

### [Routing and constraints](../05-aspnet-core/routing-and-constraints.md)

- What is the difference between conventional routing and attribute routing?
- What are route constraints? Give examples.
- Should you use route constraints for input validation?
- Two routes match the same URL. Which one wins?
- What do optional parameters, default values and catch-all parameters look like?
- What is endpoint routing?
- How do you generate URLs from routes instead of hard-coding them?

### [Controllers vs minimal APIs](../05-aspnet-core/controllers-vs-minimal-apis.md)

- What are minimal APIs, and how are they different from controllers?
- When would you choose controllers, and when minimal APIs?
- How do you organise a large minimal API project?
- How do filters work in minimal APIs?
- How does validation work in each style?
- Are minimal APIs faster than controllers?
- How would you move a Web API 2 controller to ASP.NET Core?

### [Model binding, validation and ProblemDetails](../05-aspnet-core/model-binding-validation-and-problemdetails.md)

- What is model binding, and where does it read data from?
- What does the [ApiController] attribute do?
- How do you validate input? Data annotations, IValidatableObject or FluentValidation?
- What is ProblemDetails, and why use it?
- What is overposting, and how do you prevent it?
- How do you write a custom model binder, and when would you need one?
- Why does a date or decimal sometimes bind wrongly?

### [Filters vs middleware](../05-aspnet-core/filters-vs-middleware.md)

- What is the difference between a filter and middleware?
- What types of filters are there, and in what order do they run?
- Should you use an exception filter or middleware for global error handling?
- How do you use dependency injection in a filter?
- In what order do global, controller and action filters run?
- Can middleware know which action will run?
- How did filters and HTTP modules work in .NET Framework compared with Core?

### [Return types and status codes](../05-aspnet-core/return-types-and-status-codes.md)

- What is the difference between returning T, IActionResult and ActionResult\<T\>?
- What is the difference between 401 and 403?
- What should a POST that creates a resource return?
- What is the difference between 400 and 422, and between 400 and 500?
- What are TypedResults, and how are they different from Results?
- How does content negotiation work?
- What happens when an action returns null?

### [Global error handling](../05-aspnet-core/global-error-handling.md)

- How do you handle exceptions globally in ASP.NET Core?
- What is the difference between an exception filter and exception handling middleware?
- What is ProblemDetails, and why use it?
- Should the API show the exception message and stack trace to the client?
- How do you return different status codes for different exceptions?
- What happens if the response has already started when the exception is thrown?
- How did you handle errors globally in .NET Framework?
- Exceptions or result objects for business errors?

### [Authentication: JWT bearer, cookies, refresh tokens](../05-aspnet-core/authentication-jwt-bearer-cookies-refresh-tokens.md)

- What is a JWT, and what are its parts?
- What does the server check when it validates a JWT?
- Cookies or JWT: which do you use and when?
- Where should an Angular app store the token?
- What is a refresh token, and how do you make it safe?
- How do you log a user out when you use JWT?
- What is the difference between 401 and 403?
- How do you protect an API with Microsoft Entra ID?

### [Authorization: roles, claims and policies](../05-aspnet-core/authorization-roles-claims-and-policies.md)

- What is the difference between authentication and authorization?
- What is the difference between roles, claims and policies?
- How do you write a custom authorization rule?
- What is resource-based authorization?
- How do you make every endpoint require login by default?
- If a method has two Authorize attributes, how are they combined?
- Is an Angular route guard enough to protect a page?
- How did you do authorization in .NET Framework?

### [ASP.NET Core Identity](../05-aspnet-core/aspdotnet-core-identity.md)

- What is ASP.NET Core Identity?
- How does Identity store passwords?
- What is the difference between UserManager and SignInManager?
- How do you use Identity with an Angular SPA and JWT?
- How does lockout work?
- What is the security stamp?
- How would you move users from ASP.NET Identity 2 (.NET Framework) to ASP.NET Core Identity?
- When would you not use ASP.NET Core Identity?

### [CORS, antiforgery and security headers](../05-aspnet-core/cors-antiforgery-and-security-headers.md)

- What is CORS, and why do we need it?
- What is a preflight request?
- How do you set up CORS in ASP.NET Core, and what are the common mistakes?
- What is CSRF, and how does antiforgery stop it?
- Does an Angular app with JWT need antiforgery tokens?
- Which security headers do you add, and what do they do?
- What is the difference between CORS and CSRF?

### [Caching in ASP.NET Core](../05-aspnet-core/caching-in-aspdotnet-core.md)

- What types of caching are there in ASP.NET Core?
- When do you use in-memory cache and when distributed cache?
- How do you keep the cache in sync with the database?
- What is a cache stampede, and how do you prevent it?
- What is the difference between absolute and sliding expiration?
- What is output caching, and what does it not cache by default?
- What should you never cache, or cache with care?
- How did you cache in .NET Framework apps?

### [Logging, monitoring and health checks](../05-aspnet-core/logging-monitoring-and-health-checks.md)

- What are the log levels, and which do you use in production?
- What is structured logging, and why is it better?
- Why use Serilog or NLog if ASP.NET Core has ILogger?
- What is distributed tracing and correlation?
- What is OpenTelemetry, and how does it work with Azure?
- What are health checks, and what is liveness vs readiness?
- What should you never log?
- How would you find why one API is slow in production?

### [Background work: BackgroundService, Hangfire, queues](../05-aspnet-core/background-work-backgroundservice-hangfire-queues.md)

- How do you run background tasks in ASP.NET Core?
- How do you use DbContext inside a BackgroundService?
- What happens if ExecuteAsync throws an exception?
- BackgroundService, Hangfire or a message queue: how do you choose?
- What is Hangfire, and how does it work?
- Why is fire-and-forget with Task.Run risky in a web app?
- How does the API tell the Angular app that a long job is done?
- What happens to background jobs on shutdown or in IIS?

### [API versioning, pagination and filtering](../05-aspnet-core/api-versioning-pagination-and-filtering.md)

- What are the ways to version a REST API?
- How do you retire an old API version?
- What is the difference between offset paging and keyset paging?
- What should a paged API response contain?
- How do you build filtering when most filters are optional?
- How do you let clients sort by any column safely?
- Why must you sort before you page?

### [Rate limiting](../05-aspnet-core/rate-limiting.md)

- What is rate limiting, and why do we need it?
- Explain fixed window, sliding window, token bucket and concurrency limiters.
- What is a partition key in rate limiting?
- Your API runs on 4 instances in Azure App Service. Does the built-in limiter still work?
- Why is the default rejection status 503, and what should you set?
- Where should UseRateLimiter go in the pipeline?
- How did you do rate limiting in .NET Framework?

### [HttpClient, IHttpClientFactory and resilience](../05-aspnet-core/httpclient-ihttpclientfactory-and-resilience.md)

- Why should you not create a new HttpClient for every request?
- What problem does IHttpClientFactory solve?
- What are named clients and typed clients?
- What is a circuit breaker, and how is it different from retry?
- Which calls is it safe to retry?
- What does AddStandardResilienceHandler do?
- How did you call external APIs safely in .NET Framework?
- Why should you pass a CancellationToken to HttpClient calls?

### [Kestrel, IIS and hosting models](../05-aspnet-core/kestrel-iis-and-hosting-models.md)

- What is Kestrel?
- What is the difference between in-process and out-of-process hosting in IIS?
- What is the ASP.NET Core Module?
- Why put a reverse proxy in front of Kestrel?
- Your ASP.NET Core app on IIS shows 500.30 or 502.5. How do you debug it?
- How does hosting differ between Azure App Service on Windows and on Linux?
- How is hosting ASP.NET Core different from hosting classic ASP.NET?

### [SignalR](../05-aspnet-core/signalr.md)

- What is SignalR, and when would you use it?
- What transports does SignalR support, and how does it choose?
- How do you send a message to one user, a group, or everyone?
- How do you scale SignalR to many servers?
- How do you secure a SignalR hub?
- Does SignalR guarantee message delivery?
- How is ASP.NET Core SignalR different from ASP.NET SignalR 2?
- Why should you not store state in hub fields?

### [gRPC basics](../05-aspnet-core/grpc-basics.md)

- What is gRPC, and how is it different from REST?
- What is a .proto file, and why are field numbers important?
- What are the four types of gRPC calls?
- How do you handle errors and timeouts in gRPC?
- Can a browser or an Angular app call gRPC?
- Is gRPC a replacement for WCF?
- How do you create and reuse gRPC channels?
- How do you add authentication and logging to a gRPC service?

### [GraphQL basics in .NET](../05-aspnet-core/graphql-basics-in-dotnet.md)

- What is GraphQL, and how is it different from REST?
- What are queries, mutations and subscriptions?
- What is the N+1 problem in GraphQL, and how do you fix it?
- How do you secure a GraphQL API?
- Why is caching harder with GraphQL?
- How do errors work in GraphQL?
- Which .NET libraries do you use for GraphQL?

### [Razor Pages, MVC views and Blazor](../05-aspnet-core/razor-pages-mvc-views-and-blazor.md)

- What is the difference between MVC views and Razor Pages?
- What is Blazor, and what are its hosting models or render modes?
- When would you choose Blazor over Angular?
- How does Blazor Server keep the UI in sync?
- How is Razor Pages or Blazor different from WebForms?
- What are tag helpers, and how are they different from HTML helpers?
- Your team needs a small internal admin tool. Which would you choose?

### [REST API design](../05-aspnet-core/rest-api-design.md)

- What is REST, and what makes an API RESTful?
- How do you name REST endpoints?
- What is idempotency? Which HTTP methods are idempotent?
- What is the difference between PUT and PATCH? And between PUT and POST?
- Which status codes do you return for create, update, delete and errors?
- How do you make a POST safe to retry, for example a payment?
- How do you design an action that is not CRUD, like approve, cancel or resend?
- How do you design an API for a long-running job, like generating a big report?
- Two users edit the same record at once. How does your API stop one from losing the other's change?
- REST vs SOAP vs gRPC: when do you use each?

### [OpenAPI and Swagger](../05-aspnet-core/openapi-and-swagger.md)

- What is OpenAPI, and how is it different from Swagger?
- How do you add Swagger to an ASP.NET Core API? What changed in .NET 9?
- How does Swashbuckle know which endpoints and models exist?
- How do you document the response types and status codes of an action?
- How do you test a JWT-protected API from Swagger UI?
- Should Swagger be turned on in production?
- What is the difference between code-first and design-first (contract-first) APIs?
- How do you keep the Angular models in sync with the API?
- How do you show several API versions in Swagger?
- How did you add Swagger to a .NET Framework Web API 2 project?

### [Native AOT and trimming](../05-aspnet-core/native-aot-and-trimming.md)

- What is Native AOT in .NET?
- When would you use Native AOT for an API, and when not?
- What is trimming, and why does reflection break it?
- What is the difference between JIT, ReadyToRun and Native AOT?
- What parts of ASP.NET Core do not work with Native AOT?
- Why do you need JSON source generation with Native AOT?
- You see warnings IL2026 and IL3050 after turning on AOT. What do you do?
- How would you build and deploy a Native AOT API to Azure with Azure DevOps?
- Can you use Native AOT with .NET Framework 4.x?

## Part 6. Data

### [RDBMS basics, keys and constraints](../06-data/rdbms-basics-keys-and-constraints.md)

- What is the difference between a primary key and a unique key?
- What is a foreign key, and what happens when you delete the parent row?
- What are candidate, alternate, composite and surrogate keys?
- IDENTITY, SEQUENCE or GUID: which would you use for a primary key?
- What does a CHECK constraint do with NULL?
- What is the difference between DBMS and RDBMS?
- What are DDL, DML, DCL and TCL?
- CHAR, VARCHAR or NVARCHAR: which would you use for a customer name?

### [Normalization and denormalization](../06-data/normalization-and-denormalization.md)

- What is normalization, and why do we do it?
- Explain 1NF, 2NF and 3NF with an example.
- What is BCNF, and how is it different from 3NF?
- What is denormalization, and when would you use it?
- What is the difference between OLTP and OLAP design?
- Is storing the unit price in OrderLines a normalization mistake?
- Would you store a list of values as comma-separated text in one column?

### [Joins](../06-data/joins.md)

- What is the difference between INNER JOIN and LEFT JOIN?
- Table A has 1, 1, 2, NULL. Table B has 1, 1, 1, 3, NULL. How many rows does each join return?
- Why does my LEFT JOIN act like an INNER JOIN?
- What is a self join? Give a real example.
- What is a CROSS JOIN, and when is it useful?
- What is the difference between JOIN and APPLY?
- NOT IN or NOT EXISTS: which do you use to find rows with no match?
- What are nested loops, merge and hash joins?

### [GROUP BY, HAVING vs WHERE, aggregate and scalar functions](../06-data/group-by-having-vs-where-aggregate-and-scalar-functions.md)

- What is the difference between WHERE and HAVING?
- What is the logical order in which SQL Server processes a query?
- What is the difference between COUNT(*), COUNT(column) and COUNT(DISTINCT column)?
- Can you use a column in SELECT that is not in GROUP BY?
- What is the difference between ISNULL and COALESCE?
- What are ROLLUP, CUBE and GROUPING SETS?
- Why is a scalar user-defined function in a WHERE clause slow?
- What does DATEDIFF(YEAR, '2025-12-31', '2026-01-01') return?

### [Window functions](../06-data/window-functions.md)

- What is the difference between ROW_NUMBER, RANK and DENSE_RANK?
- What is the difference between GROUP BY and a window function?
- How do you get the latest record for each customer?
- Why can't you use ROW_NUMBER in a WHERE clause?
- How do you calculate a running total?
- What do LAG and LEAD do?
- Why does LAST_VALUE return the current row's value?
- How do you find the median salary in each department?

### [Subqueries and CTEs](../06-data/subqueries-and-ctes.md)

- What is a CTE, and why use it instead of a subquery?
- What is a correlated subquery?
- How does a recursive CTE work?
- What is the difference between a CTE, a temp table and a derived table?
- Can you update or delete through a CTE?
- What do ANY, ALL and IN mean with a subquery?
- How do you generate a list of dates between two dates?

### [Temp tables vs table variables](../06-data/temp-tables-vs-table-variables.md)

- What is the difference between a temp table and a table variable?
- Why did my query get slow when the table variable got bigger?
- What happens to a temp table and a table variable on ROLLBACK?
- What is the difference between #temp and ##temp tables?
- Can you create an index on a table variable?
- What is a table-valued parameter?
- Which would you use inside a user-defined function, and why?

### [Views](../06-data/views.md)

- What is a view, and why would you use one?
- Can you insert, update or delete through a view?
- What is an indexed view, and when would you use it?
- What does WITH SCHEMABINDING do?
- Why should you not use SELECT * in a view?
- Can a view have ORDER BY?
- What is the difference between a view, a stored procedure and a function?
- How do views help with security?

### [Stored procedures vs functions](../06-data/stored-procedures-vs-functions.md)

- What is the difference between a stored procedure and a function?
- What are the types of user-defined functions?
- Why can scalar functions make a query slow?
- Why do we use stored procedures? Are they still needed with an ORM?
- What is parameter sniffing?
- Why should you not name procedures with the sp_ prefix?
- How do you return data from a stored procedure?
- Can you use a function in a CHECK constraint or a computed column?

### [Triggers and magic tables](../06-data/triggers-and-magic-tables.md)

- What are magic tables in SQL Server?
- What is the difference between AFTER and INSTEAD OF triggers?
- Does a trigger run once per row or once per statement?
- What are the disadvantages of triggers?
- What happens if you call ROLLBACK inside a trigger?
- What are DDL triggers and logon triggers used for?
- How else can you audit changes without triggers?

### [Indexes](../06-data/indexes.md)

- What is the difference between a clustered and a non-clustered index?
- What is a covering index, and what does INCLUDE do?
- In a composite index, does the column order matter?
- Why are too many indexes bad?
- What makes a query unable to use an index (non-SARGable)?
- Why is a GUID a poor clustered key?
- What is the difference between index rebuild and reorganize?
- What are columnstore indexes?

### [Execution plans and query tuning](../06-data/execution-plans-and-query-tuning.md)

- How do you find and fix a slow query?
- What is the difference between an estimated and an actual execution plan?
- What is the difference between an index seek and an index scan?
- What are statistics, and what happens when they are stale?
- A query is fast in SSMS but slow from the application. Why?
- What is Query Store, and how do you use it?
- Explain Nested Loops, Merge Join and Hash Match.
- How do you tune a slow query that EF generates?
- How do you page through millions of rows?

### [Transactions, ACID and isolation levels](../06-data/transactions-acid-and-isolation-levels.md)

- What is a transaction, and what does ACID mean?
- What are the isolation levels in SQL Server, and which is the default?
- What is the difference between RCSI and SNAPSHOT isolation?
- What happens with nested transactions in SQL Server?
- Why do we use SET XACT_ABORT ON?
- What is a lost update, and how do you prevent it?
- What should you know about TransactionScope?
- Does EF save changes in a transaction?
- What is MERGE, and is it safe for upserts?

### [Locks, blocking and deadlocks](../06-data/locks-blocking-and-deadlocks.md)

- What is the difference between blocking and a deadlock?
- How do you find and fix a deadlock?
- What is the update (U) lock for?
- What is lock escalation?
- What are the risks of NOLOCK?
- How do you troubleshoot a blocking problem in production?
- How should the application handle deadlocks?

### [DELETE vs TRUNCATE vs DROP, identity values](../06-data/delete-vs-truncate-vs-drop-identity-values.md)

- What is the difference between DELETE, TRUNCATE and DROP?
- Can TRUNCATE be rolled back?
- What is the difference between SCOPE_IDENTITY, @@IDENTITY and IDENT_CURRENT?
- Why are there gaps in identity values?
- How do you reset or set an identity value?
- What is the difference between IDENTITY and SEQUENCE?
- How do you delete duplicate rows and keep one?

### [UNION, INTERSECT and EXCEPT](../06-data/union-intersect-and-except.md)

- What is the difference between UNION and UNION ALL?
- What are the rules for writing a UNION?
- What do INTERSECT and EXCEPT do?
- How do you find rows in table A that are not in table B?
- Why does NOT IN return no rows when the list has a NULL?
- What is the result of mixing UNION, INTERSECT and EXCEPT without brackets?
- What is the difference between UNION and JOIN?

### [Collation](../06-data/collation.md)

- What is collation in SQL Server?
- What do CI, CS, AI and AS mean?
- At which levels can you set collation, and which one wins?
- You get the error "Cannot resolve the collation conflict". What is the cause and the fix?
- How do you do a case-sensitive search when the database is case-insensitive?
- How do you change the collation of an existing database?
- Can collation affect performance?
- Why does `'Ravi'` match `'ravi'` in EF but not in a C# list?

### [Cursors and why to avoid them](../06-data/cursors-and-why-to-avoid-them.md)

- What is a cursor in SQL Server?
- Why should we avoid cursors?
- What are the types of cursors?
- How would you replace a cursor?
- Is a WHILE loop better than a cursor?
- When is a cursor the right choice?
- What is the C# version of this mistake?

### [SQL Server tools: SSMS, Query Store, Profiler, SSIS, SSRS](../06-data/sql-server-tools-ssms-query-store-profiler-ssis-ssrs.md)

- Which SQL Server tools have you used, and for what?
- What is Query Store, and how does it help?
- What is SQL Server Profiler, and what should you use instead?
- What is SSIS, and when would you use it?
- What is SSRS?
- A query was fast last week and slow today. How do you find out why?
- How do you deploy database changes with Azure DevOps?

### [Database design round](../06-data/database-design-round.md)

- How do you model a many-to-many relationship?
- How do you keep the history of price or status changes?
- How would the design change for many sellers or tenants?
- How do you change the schema of a live system without downtime?
- How do you stop two people from booking the same seat?

### [ADO.NET: connected vs disconnected, DataReader vs DataSet](../06-data/adodotnet-connected-vs-disconnected-datareader-vs-dataset.md)

- What is ADO.NET, and what are its main objects?
- What is the difference between connected and disconnected architecture?
- DataReader vs DataSet: which is faster, and when do you use each?
- Can you use a DataReader after you close the connection?
- How does `SqlDataAdapter.Update` know what to save?
- What is the difference between DataSet and DataTable? What is a typed DataSet?
- How do you handle NULL values with a DataReader?
- Is ADO.NET still used in modern .NET?

### [ADO.NET: commands, execute methods and connection pooling](../06-data/adodotnet-commands-execute-methods-and-connection-pooling.md)

- What is the difference between ExecuteNonQuery, ExecuteScalar and ExecuteReader?
- What is connection pooling, and how does it work in ADO.NET?
- You get "Timeout expired... obtaining a connection from the pool". What do you check?
- What is pool fragmentation?
- Why should you always use `using` with SqlConnection, SqlCommand and SqlDataReader?
- How do you call a stored procedure and read its output parameter and return value?
- How do you run several commands in one transaction in ADO.NET?
- What is the difference between System.Data.SqlClient and Microsoft.Data.SqlClient?

### [SQL injection and parameterized queries](../06-data/sql-injection-and-parameterized-queries.md)

- What is SQL injection, and how do you prevent it?
- Are stored procedures safe from SQL injection?
- Why can you not use a parameter for a table name or column name? How do you handle it?
- Is EF Core safe from SQL injection?
- What is wrong with `Parameters.AddWithValue`?
- How do you pass a list of values, like many IDs, to an IN clause safely?
- What is second-order SQL injection?
- How do you find SQL injection in an existing codebase?

### [ORM basics](../06-data/orm-basics.md)

- What is an ORM, and why do we use it?
- What is the difference between a full ORM and a micro ORM?
- What are the disadvantages of an ORM?
- What is the object-relational impedance mismatch?
- What is change tracking in an ORM?
- What ORMs are there in .NET, and which would you pick?
- What is the difference between LINQ to SQL and Entity Framework?

### [EF6: DbContext, EDMX and the three approaches](../06-data/ef6-dbcontext-edmx-and-the-three-approaches.md)

- What are the three approaches in Entity Framework, and when do you use each?
- What is DbContext, and what does it do?
- What is an EDMX file, and what is inside it?
- What is the difference between DbContext and ObjectContext?
- What are database initializers in EF6?
- How do migrations work in EF6? What are automatic migrations?
- Your project uses EDMX. A DBA adds a column. What do you do?
- Is lazy loading on by default in EF6? How does it work?

### [EF Core: DbContext, DbSet and change tracking](../06-data/ef-core-dbcontext-dbset-and-change-tracking.md)

- What is DbContext, and what is its lifetime in a web app?
- What are the entity states in EF Core?
- How does change tracking work? What is DetectChanges?
- What is the difference between Add, Attach, Update and Remove?
- Why do you get "A second operation was started on this context instance"?
- What is identity resolution in EF Core?
- What is the difference between DbSet.Find and FirstOrDefault?
- How does SaveChanges handle transactions?
- What are global query filters in EF Core?

### [EF Core: code-first, migrations and scaffolding](../06-data/ef-core-code-first-migrations-and-scaffolding.md)

- What is code first, and how do migrations work in EF Core?
- How do you apply migrations to production?
- What is scaffolding? When do you use it?
- How do you undo a migration?
- Two developers add migrations on separate branches. What happens after the merge?
- Why did EF rename my column by dropping it?
- What are the ways to seed data in EF Core?
- What is IDesignTimeDbContextFactory, and when do you need it?

### [Relationships and the Fluent API](../06-data/relationships-and-the-fluent-api.md)

- What is the Fluent API, and how is it different from data annotations?
- How do you configure a one-to-many relationship?
- How do you configure a many-to-many relationship?
- What is cascade delete, and what are the delete behaviours?
- What does "may cause cycles or multiple cascade paths" mean?
- How do you configure a one-to-one relationship?
- How does EF map inheritance? What are TPH, TPT and TPC?
- What conventions does EF use to find keys and foreign keys?

### [Loading data and the N+1 problem](../06-data/loading-data-and-the-n-1-problem.md)

- What is the N+1 problem, and how do you fix it?
- What is the difference between eager, lazy and explicit loading?
- How do you find N+1 queries in a running application?
- What is the cartesian explosion, and what is a split query?
- Why is lazy loading risky in a Web API?
- When should you use Include, and when should you use Select?
- Can the N+1 problem happen between Angular and the API?

### [Tracking vs AsNoTracking and EF Core performance](../06-data/tracking-vs-asnotracking-and-ef-core-performance.md)

- What is change tracking in Entity Framework?
- When do you use AsNoTracking, and when not?
- I load an entity with AsNoTracking, change it and call SaveChanges. What happens?
- What is the difference between AsNoTracking and AsNoTrackingWithIdentityResolution?
- Are results of a Select projection tracked?
- An EF Core query is slow. How do you find and fix the problem?
- What is a cartesian explosion, and what does AsSplitQuery do?
- How do you update or delete many rows with EF Core?
- What are DbContext pooling and compiled queries?
- Why are large inserts slow in EF6, and how do you fix them?

### [Raw SQL and Dapper vs EF Core](../06-data/raw-sql-and-dapper-vs-ef-core.md)

- When would you use raw SQL or Dapper instead of EF Core LINQ?
- What is Dapper, and how is it different from EF Core?
- What is the difference between FromSqlRaw, FromSqlInterpolated and FromSql?
- How do you call a stored procedure from .NET?
- Can you add LINQ after FromSql?
- How do you use EF Core and Dapper in the same transaction?
- Is Dapper faster than EF Core?
- How do you map a one-to-many result with Dapper?

### [Concurrency: rowversion and optimistic locking](../06-data/concurrency-rowversion-and-optimistic-locking.md)

- What is the difference between optimistic and pessimistic concurrency?
- What is rowversion in SQL Server?
- How do you set up optimistic concurrency in Entity Framework?
- What do you do when DbUpdateConcurrencyException happens?
- How do you handle concurrency in a Web API with an Angular front end?
- Does the READ COMMITTED isolation level prevent lost updates?
- Two users try to buy the last item at the same time. How do you stop both from getting it?
- Does ExecuteUpdate check the rowversion?

### [Repository and Unit of Work](../06-data/repository-and-unit-of-work.md)

- What is the Repository pattern?
- What is Unit of Work?
- Do we need a repository layer with EF Core?
- What is wrong with a generic repository?
- Should a repository return IQueryable or IEnumerable?
- Where should SaveChanges be called: in the repository or in the service?
- How do you unit test code that uses EF Core?
- How does Unit of Work relate to database transactions?

### [PostgreSQL and MySQL vs SQL Server](../06-data/postgresql-and-mysql-vs-sql-server.md)

- What are the main differences between SQL Server, PostgreSQL and MySQL?
- How do you get the top 10 rows, or one page of rows, in each database?
- How do you get the id of a row you just inserted?
- Your query works in SQL Server but returns no rows in PostgreSQL. What could be wrong?
- What is MVCC, and why does PostgreSQL need VACUUM?
- What changes when you move a .NET app from SQL Server to PostgreSQL?
- Why would a company choose PostgreSQL over SQL Server?
- How does upsert work in each database?

### [NoSQL basics: MongoDB and Cosmos DB](../06-data/nosql-basics-mongodb-and-cosmos-db.md)

- What is NoSQL, and what types of NoSQL databases are there?
- When would you embed data in a document, and when would you reference another document?
- What is a partition key in Cosmos DB, and how do you choose one?
- What are Request Units in Cosmos DB?
- What are the consistency levels in Cosmos DB?
- Do MongoDB and Cosmos DB support transactions?
- How is MongoDB different from Cosmos DB?
- How do you model and query data differently in Cosmos DB compared with SQL Server?

### [Redis as a cache and data store](../06-data/redis-as-a-cache-and-data-store.md)

- What is Redis, and why is it so fast?
- When do you use IMemoryCache, and when Redis?
- What is the cache-aside pattern, and what other patterns are there?
- How do you keep Redis in sync with SQL Server?
- What is a cache stampede, and how do you prevent it?
- What happens when Redis runs out of memory or goes down?
- How do you build a distributed lock with Redis?
- Where else is Redis used in ASP.NET Core apps, beyond caching?
- Can Redis be the main database?

### [SQL vs NoSQL: how to choose](../06-data/sql-vs-nosql-how-to-choose.md)

- What is the difference between SQL and NoSQL databases?
- How do you choose between SQL and NoSQL for a new project?
- What is the difference between ACID and BASE?
- What is the CAP theorem?
- Is it true that NoSQL scales and SQL does not?
- Can SQL Server store flexible data like JSON?
- What is polyglot persistence? Give an example.
- You are designing a food delivery app. Which data stores would you use, and for what?
- When is NoSQL a bad choice?

## Part 7. Angular

### [How Angular works](../07-angular/how-angular-works.md)

- How does an Angular app start?
- What is a component?
- What is the difference between AOT and JIT compilation?
- Does Angular use a virtual DOM?
- What is view encapsulation?
- What are the main building blocks of Angular?
- What is the difference between AngularJS and Angular?

### [Standalone components vs NgModules](../07-angular/standalone-components-vs-ngmodules.md)

- What is a standalone component?
- What are the parts of an NgModule?
- How do you register app-wide services without an AppModule?
- How would you move a large NgModule app to standalone?
- Are NgModules deprecated?
- How does lazy loading change with standalone?

### [Data binding](../07-angular/data-binding.md)

- What are the types of data binding in Angular?
- What is the difference between interpolation and property binding?
- What is the difference between an HTML attribute and a DOM property?
- How does two-way binding work, and how do you make your own?
- Why should you not call a method in a template binding?
- How do you listen to only the Enter key?
- Is binding to `[innerHTML]` safe?

### [Component communication](../07-angular/component-communication.md)

- How do components communicate in Angular?
- What is the difference between `@Input()` and `input()`?
- How do you react when an input value changes?
- What is `@ViewChild`, and when is it available?
- What is content projection?
- How do two unrelated components share data?
- What does `EventEmitter` do, and should you use it in a service?
- What is the difference between view queries and content queries?

### [Lifecycle hooks](../07-angular/lifecycle-hooks.md)

- Name the lifecycle hooks in order.
- What is the difference between the constructor and `ngOnInit`?
- When does `ngOnChanges` run, and what does it receive?
- Why is `@ViewChild` undefined in `ngOnInit`?
- Why do I get `ExpressionChangedAfterItHasBeenCheckedError` in `ngAfterViewInit`?
- How do you clean up in a component?
- What are `afterNextRender` and `afterEveryRender`?
- What is `ngDoCheck`, and should I use it?

### [Change detection: zone.js, zoneless, OnPush](../07-angular/change-detection-zone-js-zoneless-onpush.md)

- How does change detection work in Angular?
- What is OnPush, and when is an OnPush component checked?
- What is the difference between `markForCheck()` and `detectChanges()`?
- What is zone.js, and why is Angular moving away from it?
- How do you move an app to zoneless?
- What causes `ExpressionChangedAfterItHasBeenCheckedError`?
- How would you make a slow page faster from the change detection side?
- What changed with OnPush in Angular 22?

### [Control flow: old and new syntax](../07-angular/control-flow-old-and-new-syntax.md)

- What is the difference between `*ngIf` and `@if`?
- Why is `track` required in `@for`?
- What does the `*` in `*ngIf` mean?
- What is the difference between `*ngIf` and hiding with CSS?
- What variables can you use inside `@for`?
- How do you migrate an app from the old syntax?
- What is `@let`?

### [@defer](../07-angular/at-defer.md)

- What is `@defer`, and why would you use it?
- What triggers does `@defer` support?
- What are `@placeholder`, `@loading` and `@error`?
- When does `@defer` not reduce the bundle size?
- How does `@defer` work with server-side rendering?
- How did you lazy load part of a page before Angular 17?
- How do you test a component with `@defer`?

### [Directives](../07-angular/directives.md)

- What are the types of directives in Angular?
- How do you write a custom attribute directive?
- How does a structural directive work?
- What is the difference between `@HostBinding`/`@HostListener` and the `host` property?
- What is the directive composition API?
- What is the difference between `ngClass` and `[class.x]`?
- What is `exportAs`?

### [Pipes](../07-angular/pipes.md)

- What is a pipe in Angular?
- What is the difference between a pure and an impure pipe?
- Why is a pipe better than calling a method in the template?
- How does the async pipe work, and why do we use it?
- How do you create a custom pipe?
- Why does Angular not have filter and orderBy pipes like AngularJS?
- How do you show amounts in Indian format, like ₹1,23,456.50?

### [Signals](../07-angular/signals.md)

- What is a signal in Angular?
- What is the difference between signal, computed and effect?
- Signals vs RxJS observables: when do you use which?
- You call `items().push(x)` but the screen does not update. Why?
- What is linkedSignal?
- When should you not use effect?
- How do signals change change detection?
- What is the difference between `@Input()` and `input()`?

### [resource and httpResource](../07-angular/resource-and-httpresource.md)

- What is a resource in Angular?
- What is the difference between resource, rxResource and httpResource?
- How does a resource avoid showing stale data?
- How do you show loading, error and data in the template?
- Why should you not use httpResource for POST, PUT or DELETE?
- How do you stop a resource from loading until it has the inputs it needs?
- Resource vs `toSignal` with `switchMap`: which would you use?

### [Dependency injection in Angular](../07-angular/dependency-injection-in-angular.md)

- What is dependency injection in Angular?
- What is the difference between `providedIn: 'root'` and adding a service to a component's providers?
- How does Angular find a dependency? Explain hierarchical injectors.
- What is the difference between `inject()` and constructor injection?
- What is an InjectionToken, and when do you need one?
- Explain useClass, useValue, useFactory and useExisting.
- Why did a lazy-loaded module get its own copy of a service?
- What do `@Self`, `@SkipSelf`, `@Optional` and `@Host` do?

### [Routing and lazy loading](../07-angular/routing-and-lazy-loading.md)

- How do you set up routing in an Angular app?
- How do you read route parameters? Snapshot or observable?
- What is lazy loading, and how do you do it?
- What is the difference between `pathMatch: 'full'` and `'prefix'`?
- What are preloading strategies?
- How do child routes work?
- The app works, but refreshing on /orders/1042 gives a 404. Why?
- What is the difference between `router.navigate` and `router.navigateByUrl`?

### [Guards and resolvers](../07-angular/guards-and-resolvers.md)

- What are route guards, and which types are there?
- What is the difference between functional and class-based guards?
- Why return a UrlTree instead of calling `router.navigate()` inside a guard?
- What is the difference between canActivate and canMatch?
- How do you warn the user about unsaved changes?
- What is a resolver, and when would you not use one?
- Is a route guard enough to secure an admin page?

### [Template-driven vs reactive forms](../07-angular/template-driven-vs-reactive-forms.md)

- What is the difference between template-driven and reactive forms?
- When would you choose each one?
- What is the difference between `setValue` and `patchValue`?
- What is the difference between touched and dirty?
- What are typed forms, and why is a control typed `string | null`?
- Why are template-driven forms called asynchronous?
- How do you show validation errors that come back from the .NET API?
- What does `updateOn` do?

### [Validators and dynamic forms](../07-angular/validators-and-dynamic-forms.md)

- How do you write a custom validator?
- How does an async validator work, and how do you avoid an API call on every key press?
- How do you validate two fields together, like password and confirm password?
- How do you add and remove fields at run time?
- How do you make a field required only in some cases?
- How would you build a form from a JSON config sent by the server?
- How do you add a custom validator to a template-driven form?
- What is ControlValueAccessor?

### [Signal Forms](../07-angular/signal-forms.md)

- What are Signal Forms?
- How are Signal Forms different from reactive forms?
- How do you add validation in Signal Forms?
- How do you write cross-field and conditional rules?
- How do you read form state, like valid or touched?
- Would you use Signal Forms in production today?
- How do you submit a Signal Form and show server errors?

### [HttpClient and interceptors](../07-angular/httpclient-and-interceptors.md)

- What is HttpClient, and how is it different from fetch?
- What is an interceptor, and what have you used it for?
- How do you add a JWT token to every request?
- Why do you call `req.clone()` instead of changing the request?
- What is the difference between class-based and functional interceptors?
- In which order do interceptors run?
- How do you handle errors in one place but still let a screen show its own message?
- How do you refresh an expired token in an interceptor?
- Why did my HTTP call not go out? Or why did it go out twice?
- How do you test a service or an interceptor that uses HttpClient?

### [State management: services, NgRx Store, NgRx Signal Store](../07-angular/state-management-services-ngrx-store-ngrx-signal-store.md)

- How do you share data between components that are not parent and child?
- Explain NgRx Store: actions, reducers, selectors and effects.
- When would you use NgRx, and when is a service enough?
- What is NgRx Signal Store, and how is it different from NgRx Store?
- Why must state be immutable?
- How do you handle loading and error state for an API call?
- What is the facade pattern with NgRx?
- How would you move an app from NgRx Store to Signal Store, or from services to NgRx?

### [Performance in Angular](../07-angular/performance-in-angular.md)

- An Angular screen is slow. How do you find the cause?
- What is OnPush change detection, and how does it help?
- Why do `track` and `trackBy` matter?
- How do you reduce the bundle size?
- What is lazy loading, and what are preloading strategies?
- Why should you avoid calling methods in templates?
- How do you show 10,000 rows without freezing the browser?
- What does `runOutsideAngular` do, and do you still need it?
- How do you find and fix memory leaks in Angular?

### [SSR and hydration](../07-angular/ssr-and-hydration.md)

- What is SSR, and why would you use it?
- What is hydration? How is it different from what Angular Universal did before?
- Explain CSR, SSR and prerendering. Can one app use all three?
- What problems do you face when code runs on the server?
- Why might the API be called twice with SSR, and how do you stop it?
- What is a hydration mismatch, and how do you fix it?
- What are event replay and incremental hydration?
- How would you host an Angular SSR app with a .NET API on Azure?

### [Security in Angular](../07-angular/security-in-angular.md)

- How does Angular protect against XSS?
- What is DomSanitizer, and when is it safe to bypass it?
- Where should an Angular app keep the JWT token?
- How does XSRF protection work between Angular and ASP.NET Core?
- Are route guards enough to protect admin pages?
- Can you keep an API key in `environment.ts`?
- What is a Content Security Policy, and how does it help an Angular app?
- How do you add Microsoft Entra ID (Azure AD) login to an Angular app?

### [Angular Material and component libraries](../07-angular/angular-material-and-component-libraries.md)

- What is the difference between Angular Material and the Angular CDK?
- How do you change Material's look without breaking it on every upgrade?
- How do you build a Material table with paging and sorting from a .NET API?
- How do you open a Material dialog and pass data in and out?
- How do you choose a component library for a project?
- What changed in Angular Material 15, and how did you upgrade?
- Why wrap library components in your own components?
- How do Material form fields show validation errors?

### [Internationalization and accessibility](../07-angular/internationalization-and-accessibility.md)

- How does Angular's built-in i18n work?
- Built-in i18n or ngx-translate or Transloco: which would you choose?
- How do you handle plurals and gender in translations?
- How do you show dates, numbers and currency for Indian users?
- What do you do to make an Angular app accessible?
- Why is `<div (click)>` worse than `<button>`?
- How does a screen reader user know that something changed on the page?
- How do you test accessibility?

### [Angular CLI, builds, environments and proxy config](../07-angular/angular-cli-builds-environments-and-proxy-config.md)

- What is `angular.json`, and what does it hold?
- How do environment files work, and what is their weakness?
- How do you call a local .NET API from `ng serve` without CORS errors?
- What is the difference between the old webpack builder and the new application builder?
- Why do deep links return 404 after deployment, and how do you fix it?
- How do you build and deploy an Angular app with Azure DevOps?
- What is AOT, and why is it the default?
- Which CLI commands do you use every week, and what does `ng update` do?
- What are bundle budgets, and what do you do when a build fails on one?

### [Monorepos with Nx](../07-angular/monorepos-with-nx.md)

- What is a monorepo, and why would a team use Nx?
- Monorepo or polyrepo: how do you decide?
- How does `nx affected` work?
- What is computation caching, and what does Nx Cloud add?
- How do you organize libraries in an Nx workspace?
- How do you stop one team from importing another team's internal code?
- Nx or a plain Angular CLI workspace with many projects?
- How do you upgrade Angular in an Nx workspace?

### [Observable vs Promise, hot vs cold](../07-angular/observable-vs-promise-hot-vs-cold.md)

- What is the difference between an Observable and a Promise?
- What are hot and cold observables?
- Why does my component make two HTTP calls for one `http.get`?
- What is the difference between `share` and `shareReplay`?
- When would you convert an observable to a promise?
- Is an observable synchronous or asynchronous?
- How do you make a promise-based library work with `switchMap`?

### [Subjects](../07-angular/subjects.md)

- What is a Subject, and how is it different from an Observable?
- What is the difference between Subject, BehaviorSubject, ReplaySubject and AsyncSubject?
- Why do we expose `asObservable()` instead of the subject itself?
- What happens if you call `next()` after `complete()`?
- BehaviorSubject or signal for shared state in a new Angular app?
- Why should you not use `EventEmitter` in a service?
- How do two unrelated components share data with a subject?

### [switchMap vs mergeMap vs concatMap vs exhaustMap](../07-angular/rxjs-flattening-operators.md)

- What is the difference between switchMap, mergeMap, concatMap and exhaustMap?
- Why is switchMap the usual choice for search?
- When is switchMap the wrong choice?
- How do you limit how many requests mergeMap runs at once?
- What happens to the outer stream if one inner HTTP call fails?
- What is the difference between mergeMap and flatMap?

### [Other operators interviewers ask](../07-angular/other-operators-interviewers-ask.md)

- What is the difference between `debounceTime`, `throttleTime` and `auditTime`?
- What is the difference between `forkJoin`, `combineLatest`, `zip` and `withLatestFrom`?
- Why does my `forkJoin` never emit?
- What is the difference between `map` and `tap`?
- What is the difference between `scan` and `reduce`?
- What is the difference between `take(1)`, `first()` and `takeUntil()`?
- How do you handle errors: `catchError`, `retry` and `finalize`?
- What does `distinctUntilChanged` do with objects?
- What is the difference between `merge` and `concat`?

### [Unsubscribing and memory leaks](../07-angular/unsubscribing-and-memory-leaks.md)

- Why do we need to unsubscribe in Angular?
- Do you need to unsubscribe from `HttpClient` calls?
- What are the ways to unsubscribe in Angular?
- Why must `takeUntil` be the last operator in the pipe?
- How does `takeUntilDestroyed` work, and where can you use it?
- How do you find a memory leak in an Angular app?
- Do you need to unsubscribe from `ActivatedRoute` observables, form `valueChanges` or `@Output`?
- Is it a problem to call `subscribe` inside another `subscribe`?

### [Signals vs RxJS](../07-angular/signals-vs-rxjs.md)

- What is the difference between a signal and an observable?
- Do signals replace RxJS?
- When would you choose a signal, and when an observable?
- How do toSignal and toObservable work?
- What is the glitch problem, and do signals have it?
- Should you subscribe to an observable inside an effect, or set a signal inside subscribe?
- How do signals change the way change detection works?

### [AngularJS 1.x: $scope, controllers, directives](../07-angular/angularjs-1-x-scope-controllers-directives.md)

- What is $scope, and how is it different from $rootScope?
- What is the "dot rule", and why does ng-model inside ng-if not update the parent?
- What is the difference between service, factory and provider?
- What scope options can a directive have, and what do @, =, < and & mean?
- What is the difference between compile, link and controller in a directive?
- What is the difference between a directive and a component in AngularJS?
- How does dependency injection work in AngularJS, and why can minification break it?
- How do scopes talk to each other with events?
- What is the difference between ng-if and ng-show?
- What are filters, and why can a filter slow a page?

### [AngularJS 1.x: the digest cycle](../07-angular/angularjs-1-x-the-digest-cycle.md)

- What is the digest cycle?
- What is the difference between $apply and $digest?
- Why does the screen not update when I change $scope inside setTimeout or a jQuery event?
- What does "$digest already in progress" mean, and how do you fix it?
- What causes the "10 $digest() iterations reached" error?
- What is the difference between $watch, deep $watch and $watchCollection?
- How do you make a slow AngularJS page faster?
- How is change detection in modern Angular different from the digest cycle?

### [AngularJS vs Angular, and hybrid migration](../07-angular/angularjs-vs-angular-and-hybrid-migration.md)

- What are the main differences between AngularJS and Angular?
- How would you migrate a large AngularJS app to Angular?
- What is ngUpgrade, and what do downgradeComponent and UpgradeComponent do?
- What are the other ways to migrate, besides ngUpgrade?
- What should you change in AngularJS code before the migration starts?
- How do routing and login work in a hybrid app?
- What are the risks of a hybrid app, and how do you reduce them?

### [Moving from NgModules to standalone](../07-angular/moving-from-ngmodules-to-standalone.md)

- How would you move an existing NgModule app to standalone?
- What does the standalone schematic not do?
- How do you replace modules like RouterModule.forRoot and HttpClientModule?
- Can NgModules and standalone components live in the same app?
- What happens to SharedModule and CoreModule?
- How do lazy-loaded routes change?
- How do unit tests change after the move?

### [Moving from zone.js to zoneless](../07-angular/moving-from-zone-js-to-zoneless.md)

- What is zoneless Angular, and why would you move to it?
- How would you move an existing app to zoneless?
- What code breaks when you remove zone.js?
- What happens to NgZone.run and runOutsideAngular in a zoneless app?
- Do you need OnPush to go zoneless?
- How do unit tests change?
- What changes for server-side rendering?

### [Upgrading Angular with ng update](../07-angular/upgrading-angular-with-ng-update.md)

- How would you upgrade an Angular app from version 12 to 18?
- Why should you upgrade one major version at a time?
- What does ng update do that npm install does not?
- A third-party library does not support the new Angular version. What do you do?
- What is Angular's release and support policy?
- How do you upgrade without stopping feature work?
- Which breaking changes have you seen during Angular upgrades?

### [Micro-frontends with Angular](../07-angular/micro-frontends-with-angular.md)

- What is a micro-frontend, and when would you use one?
- How is it different from lazy loading?
- How do the parts share libraries?
- How do the parts talk to each other?
- What happens if one remote is down or broken?
- How do you keep the same look across teams?
- How do you test and deploy it?

## Part 8. Web basics, JavaScript and TypeScript

### [HTML: semantic tags, forms, accessibility](../08-web-basics/html-semantic-tags-forms-accessibility.md)

- What is semantic HTML, and why does it matter?
- What is the difference between `<div>`, `<section>` and `<article>`?
- How do you make a form accessible?
- What is ARIA, and when should you use it?
- What is the difference between GET and POST in a form?
- What is the difference between `disabled` and `readonly`?
- How do you write good alt text for images?
- How do you test a page for accessibility?
- What is the use of `<!DOCTYPE html>` and the `lang` attribute?

### [CSS: box model, specificity, positioning](../08-web-basics/css-box-model-specificity-positioning.md)

- What is the CSS box model?
- What is margin collapsing?
- What is CSS specificity, and how is it calculated?
- Why is `!important` a bad habit, and when is it acceptable?
- What is the difference between relative, absolute, fixed and sticky positioning?
- Why does `z-index: 9999` not bring my element to the front?
- What is the difference between `display: none`, `visibility: hidden` and `opacity: 0`?
- What is the difference between `px`, `em`, `rem` and `%`?
- How do Angular component styles stay scoped, and what is `::ng-deep`?
- What is the difference between a pseudo-class and a pseudo-element?

### [CSS: flexbox, grid, responsive design, Bootstrap](../08-web-basics/css-flexbox-grid-responsive-design-bootstrap.md)

- What is the difference between flexbox and CSS grid?
- What do `justify-content` and `align-items` do?
- What does `flex: 1` mean?
- What is the difference between `auto-fill` and `auto-fit` in grid?
- What is responsive design, and what is mobile-first?
- How does the Bootstrap grid work?
- Should an Angular app use Bootstrap? How?
- What are container queries?

### [JavaScript: scope, closures, this, hoisting](../08-web-basics/javascript-scope-closures-this-hoisting.md)

- What is the difference between `var`, `let` and `const`?
- What is hoisting?
- What is a closure? Give a real use.
- Why does a `for` loop with `var` and `setTimeout` print the same number three times?
- How is `this` decided in JavaScript?
- When should you not use an arrow function?
- Why does `ids.map(this.format)` fail in an Angular service?
- What is an IIFE, and is it still used?
- What is the scope chain and lexical scope?
- What is prototypal inheritance?
- What is the difference between debounce and throttle?

### [JavaScript: event loop, promises, async and await](../08-web-basics/javascript-event-loop-promises-async-and-await.md)

- JavaScript is single-threaded. How does it do things at the same time?
- What is the difference between the microtask queue and the task queue?
- What does this code print?
- What are the states of a promise?
- What is the difference between `Promise.all`, `allSettled`, `race` and `any`?
- How do you run API calls in parallel with async/await?
- How do you handle errors with async/await?
- What is the difference between a promise and an observable?
- How is JavaScript async different from C# async?

### [JavaScript: arrays, objects, copying, ES6+](../08-web-basics/javascript-arrays-objects-copying-es6.md)

- What is the difference between a shallow copy and a deep copy?
- What do `map`, `filter` and `reduce` do?
- Why does `[10, 1, 2].sort()` give `[1, 10, 2]`?
- What is the difference between `slice` and `splice`?
- What is the difference between `==` and `===`?
- What is the difference between `??` and `||`?
- Why does my Angular `OnPush` component not update after `push`?
- What is the difference between `for...in` and `for...of`?
- When would you use `Map` and `Set` instead of a plain object or array?

### [DOM, events and event delegation](../08-web-basics/dom-events-and-event-delegation.md)

- What is event bubbling and capturing?
- What is event delegation, and why use it?
- What is the difference between `event.target` and `event.currentTarget`?
- What is the difference between `preventDefault` and `stopPropagation`?
- What is the difference between `innerHTML`, `innerText` and `textContent`?
- What is the difference between `DOMContentLoaded` and `load`?
- How do you handle DOM events in Angular, and why avoid touching the DOM directly?
- How do you create and listen to a custom event?
- How do you add many elements to the page without making it slow?

### [jQuery in classic .NET apps](../08-web-basics/jquery-in-classic-dotnet-apps.md)

- Why was jQuery so popular, and do we still need it?
- How does unobtrusive validation work in MVC 5?
- How do you send an anti-forgery token with an AJAX post?
- What is the difference between `.on()`, `.click()`, `.bind()` and `.live()`?
- Why do jQuery handlers stop working after an UpdatePanel refresh in WebForms?
- What is the difference between `.attr()` and `.prop()`?
- What are common jQuery AJAX mistakes with MVC 5 and Web API 2?
- Should you use jQuery inside Angular?
- How would you secure and upgrade an old jQuery version?

### [Browser storage and cookies](../08-web-basics/browser-storage-and-cookies.md)

- What is the difference between localStorage, sessionStorage and cookies?
- Where should you store a JWT access token in an Angular app?
- What do HttpOnly, Secure and SameSite do?
- What is the difference between a session cookie and a persistent cookie?
- How does Angular protect against CSRF when you use cookies?
- When would you use IndexedDB instead of localStorage?
- How do you sync a value across open tabs?
- What can go wrong if you put too much in cookies?

### [How the browser loads and renders a page](../08-web-basics/how-the-browser-loads-and-renders-a-page.md)

- What happens when you type a URL and press Enter?
- What is the difference between defer and async on a script tag?
- What is the critical rendering path?
- What is the difference between reflow and repaint?
- What is the difference between DOMContentLoaded and load?
- Why does an Angular app show a blank page at first, and how do you fix it?
- What does the GPU do in rendering, and what is a layer?

### [TypeScript: types, interfaces, unions, narrowing](../08-web-basics/typescript-types-interfaces-unions-narrowing.md)

- What is the difference between an interface and a type alias?
- What is the difference between any, unknown and never?
- What is type narrowing? Name the ways to do it.
- What is a discriminated union and why is it useful?
- Should you use an enum or a union of string literals?
- What does strict mode change in an Angular project?
- What is structural typing? How is it different from C#?
- What is the difference between `as`, `satisfies` and a type annotation?
- What is a `.d.ts` declaration file?

### [TypeScript: generics, utility types, decorators](../08-web-basics/typescript-generics-utility-types-decorators.md)

- What are generics in TypeScript and why use them?
- How are TypeScript generics different from C# generics?
- Explain Partial, Pick, Omit and Record with real examples.
- How would you write Partial yourself?
- What is a decorator? What does @Component actually do?
- What are the two kinds of decorators in TypeScript?
- When would you write your own decorator?
- What does keyof do? What about typeof in a type position?

### [Web performance and Core Web Vitals](../08-web-basics/web-performance-and-core-web-vitals.md)

- What are Core Web Vitals?
- How would you improve LCP for an Angular page?
- How would you fix a poor INP score?
- What causes layout shift, and how do you prevent it?
- What is the difference between lab data and field data?
- What would you check first when a page is slow, end to end?
- How do you stop the JavaScript bundle from growing over time?

### [HTTP basics from the browser's side](../08-web-basics/http-basics-from-the-browser-s-side.md)

- What is CORS, and why do you get a CORS error in the browser but not in Postman?
- What is a preflight request, and when does the browser send one?
- What is the difference between PUT, POST and PATCH?
- What is the difference between no-cache and no-store?
- What is the difference between 401 and 403?
- How do cookies and CORS work together?
- What is the difference between HTTP/1.1 and HTTP/2?
- What happens when you return a redirect to an Angular HttpClient call?

## Part 9. Full stack end to end

### [The life of a request](../09-full-stack/the-life-of-a-request.md)

- What happens when a user clicks Save until the screen shows "Saved"?
- What is a CORS preflight, and when does the browser send it?
- In what order does middleware run, and why does the order matter?
- A page is slow. How do you find which layer is slow?
- What happens if the user leaves the page while the request is still running?
- How does a request reach your code under IIS, in .NET Framework and in ASP.NET Core?
- What does it mean that HttpClient Observables are "cold"?
- Where does connection pooling fit in this flow?

### [Login end to end](../09-full-stack/login-end-to-end.md)

- Walk me through your login flow, end to end.
- Where do you store the JWT in Angular, and why?
- Why use both an access token and a refresh token?
- Ten API calls get 401 at the same time. What does your interceptor do?
- Is an Angular route guard enough to protect a page?
- How does the API validate a JWT? What is inside one?
- What is the difference between 401 and 403?
- How would this change with Microsoft Entra ID?
- How do you protect the login from password guessing?

### [A CRUD feature end to end](../09-full-stack/a-crud-feature-end-to-end.md)

- Walk me through how you build a CRUD feature, from table to screen.
- Why use DTOs instead of returning EF entities?
- Which status codes do you return for each CRUD operation?
- What is the difference between PUT and PATCH?
- Two users edit the same product at the same time. What happens?
- Where do you validate: in Angular or in the API?
- After a save, how do you refresh the list?
- Hard delete or soft delete?
- How would you build the same feature in .NET Framework 4.6.1?

### [Pagination, sorting and filtering end to end](../09-full-stack/pagination-sorting-and-filtering-end-to-end.md)

- How do you build paging, sorting and filtering end to end?
- When is client-side paging fine, and when do you need server-side paging?
- Why must you sort before paging, and why add a tie-breaker?
- How do you let users sort by any column safely?
- Why do you keep the list state in the URL?
- Page 1 is fast, but page 5,000 is slow. Why, and how do you fix it?
- How do you get the total count, and what does it cost?
- The user types fast in the search box, and the results show the wrong search. Why?
- Search must find "ram" anywhere in the name, on millions of rows. How do you make it fast?

### [File upload and download end to end](../09-full-stack/file-upload-and-download-end-to-end.md)

- How do you upload a file from Angular to a .NET API?
- How do you show upload progress?
- Where do you store uploaded files, and why?
- How do you make file upload safe?
- How do you handle very large files, like 1 GB videos?
- How do you download a file that needs a JWT, and keep its name?
- Upload works locally but fails in production with 413 or 404.13. Why?
- How did you do file upload in .NET Framework 4.6.1 with Web API 2?

### [Error handling end to end](../09-full-stack/error-handling-end-to-end.md)

- Walk me through how an error travels from SQL Server to the user's screen.
- What is ProblemDetails, and why should Angular care?
- Which status codes do you return for which errors?
- How do you show server validation errors next to the right form field in Angular?
- What should the user see for a 500 error, and what should the developer see?
- Should the interceptor handle every error, or should components handle them?
- What is the difference between Angular's ErrorHandler and an HTTP interceptor?
- How did you do this in .NET Framework Web API 2 and AngularJS?

### [Real-time updates with SignalR and Angular](../09-full-stack/real-time-updates-with-signalr-and-angular.md)

- How do you connect an Angular app to a SignalR hub?
- How do you send a JWT to a SignalR hub?
- SignalR or polling? When would you choose each?
- What happens when the connection drops, and how do you handle it?
- Should the SignalR message carry the full data, or only say that something changed?
- How do you scale SignalR when the API runs on many servers in Azure?
- How do you test or debug SignalR in an Angular app?

### [API contracts and generated TypeScript clients](../09-full-stack/api-contracts-and-generated-typescript-clients.md)

- How do you keep Angular models in sync with the .NET API?
- What is a breaking change in an API contract?
- What is the difference between code-first and design-first APIs?
- What data types cause trouble between C# and TypeScript?
- Do you commit the generated client, or generate it during the build?
- Which tools have you used to generate clients, and how do they differ?
- How did you share contracts on .NET Framework, and what changed with modern .NET?

### [Configuration across environments](../09-full-stack/configuration-across-environments.md)

- How do you manage settings for Dev, QA and Production in a .NET and Angular app?
- What is the problem with Angular environment.ts files?
- Where do you keep secrets, like the SQL Server connection string?
- In what order does ASP.NET Core read configuration, and why does it matter?
- How do you do this on .NET Framework 4.6.1?
- How do you turn a feature on in QA but off in Production?
- What can go wrong with configuration, and how do you catch it early?

### [Logging and correlation IDs across the stack](../09-full-stack/logging-and-correlation-ids-across-the-stack.md)

- What is a correlation ID, and why do you need one?
- How does the ID travel from Angular to the API and on to other services?
- What is W3C trace context, and how does .NET use it?
- How do you link a frontend error to the backend logs?
- How do you include the correlation ID in every log line without writing it in each log call?
- How would you trace a slow request down to the SQL query?
- What should you never log, and how do you keep logs safe?

## Part 10. Testing and quality

### [The testing pyramid](../10-testing/the-testing-pyramid.md)

- What is the testing pyramid?
- What is the difference between a unit test and an integration test?
- What makes a good unit test?
- Why are end-to-end tests flaky, and how do you reduce it?
- Is 100% code coverage a good goal?
- Where do you put which test in a full stack .NET and Angular app?
- How do you test legacy code that has no tests?

### [Unit tests: xUnit, NUnit, MSTest](../10-testing/unit-tests-xunit-nunit-mstest.md)

- What is a unit test, and what makes it good?
- What is the difference between xUnit, NUnit and MSTest?
- What is the difference between Fact and Theory in xUnit?
- How do you do setup and teardown in xUnit?
- How do you test that a method throws an exception?
- How do you test code that uses DateTime.Now or random numbers?
- Should you test private methods?
- Why should a test not be async void?

### [Mocking: Moq and NSubstitute](../10-testing/mocking-moq-and-nsubstitute.md)

- What is the difference between a mock, a stub and a fake?
- How does Moq work, and what can it not mock?
- What is the difference between Moq and NSubstitute?
- What is the difference between loose and strict mocks?
- How do you mock HttpClient?
- Should you mock DbContext?
- How do you check that something was logged?
- What is over-mocking, and why is it a problem?

### [Integration tests: WebApplicationFactory and Testcontainers](../10-testing/integration-tests-webapplicationfactory-and-testcontainers.md)

- What is WebApplicationFactory, and how does it work?
- How do you replace a service or a setting in an integration test?
- Why use Testcontainers instead of the EF Core in-memory provider?
- How do you keep integration tests independent when they share one database?
- How do you test endpoints that need [Authorize]?
- How do you run Testcontainers tests in Azure DevOps?
- Integration tests are slow. How do you speed them up?
- How do you write integration tests for a .NET Framework Web API 2 app?

### [Testing classic MVC 5 and Web API 2 code](../10-testing/testing-classic-mvc-5-and-web-api-2-code.md)

- How do you unit test an MVC 5 controller action?
- How do you test code that uses HttpContext.Current, Session or User?
- Why does validation not work in a controller unit test?
- How do you unit test a Web API 2 controller?
- How do you test routes in MVC 5?
- How do you test a custom action filter?
- How do you add tests to a legacy .NET Framework app that has none?
- How do tests help when you move from .NET Framework to .NET Core?

### [Test-driven development in practice](../10-testing/test-driven-development-in-practice.md)

- What is TDD? Explain the cycle.
- What are the benefits of TDD, and what does it cost?
- Do you use TDD on every task?
- What is the difference between TDD and writing unit tests after the code?
- How do you do TDD when the code needs a database or an API?
- Can you use TDD on old code with no tests?
- What is the difference between TDD and BDD?
- In a live coding round, how would you use TDD?

### [Angular unit tests: Jasmine, Karma and Vitest](../10-testing/angular-unit-tests-jasmine-karma-and-vitest.md)

- What is the difference between Jasmine and Karma?
- Why did Angular move from Karma to Vitest?
- How would you move an old project from Jasmine and Karma to Vitest?
- What is TestBed, and when do you not need it?
- What is a spy? How do you use one?
- How do you test asynchronous code?
- What is the difference between toBe and toEqual?
- What do you unit test in an Angular app, and what do you skip?

### [Testing Angular components, services and HTTP calls](../10-testing/testing-angular-components-services-and-http-calls.md)

- How do you test an Angular component?
- What does fixture.detectChanges() do, and when do you call it?
- How do you test a service that makes HTTP calls?
- How do you test an HTTP interceptor?
- How do you test inputs and outputs?
- How do you handle child components in a test?
- How do you test routing and guards?
- How do you test a component that uses signals?
- How do you test a reactive form?

### [End-to-end tests: Playwright, Cypress, Selenium](../10-testing/end-to-end-tests-playwright-cypress-selenium.md)

- What is an end-to-end test, and how many should you have?
- Playwright, Cypress or Selenium: which do you choose, and why?
- How is Cypress different from Selenium inside?
- Your E2E tests are flaky. What do you do?
- What are implicit, explicit and fluent waits in Selenium?
- What is the Page Object Model?
- How do you handle login and test data?
- Should an E2E test use the real API or a fake one?
- Where do E2E tests run in your pipeline?

### [Code quality: analyzers, SonarQube, code review](../10-testing/code-quality-analyzers-sonarqube-code-review.md)

- How do you keep code quality high in your team?
- What is SonarQube, and what is a quality gate?
- SonarQube shows 5,000 issues on an old project. What do you do?
- What do you look for in a code review?
- How do you give review comments without upsetting people?
- What is cyclomatic complexity, and what is cognitive complexity?
- Is 100% code coverage a good goal?
- How do you set up branch policies in Azure DevOps?
- Do static analysis tools replace code review?

## Part 11. Design principles, patterns and architecture

### [Single responsibility principle](../11-design-architecture/single-responsibility-principle.md)

- What is the single responsibility principle?
- How do you know a class breaks SRP?
- Can you give a real example where you applied SRP?
- Can SRP be overdone?
- How does SRP relate to cohesion and coupling?
- How do you apply SRP in Angular?
- Does SRP apply to microservices?

### [Open-closed principle](../11-design-architecture/open-closed-principle.md)

- What is the open-closed principle?
- How do you remove a big switch statement?
- Which design patterns help you follow the open-closed principle?
- How do you add caching to a repository without changing it?
- Where does ASP.NET Core itself follow this principle?
- Can you apply the open-closed principle too early?
- What is the difference between extending with inheritance and with interfaces?

### [Liskov substitution principle](../11-design-architecture/liskov-substitution-principle.md)

- What is the Liskov substitution principle?
- Why is the Square and Rectangle example a problem?
- How do you find code that breaks this principle?
- Does the .NET framework itself break it anywhere?
- How is it linked to the open-closed principle?
- How do you fix a class that breaks the principle?
- Can a child class throw an exception that the parent does not?

### [Interface segregation principle](../11-design-architecture/interface-segregation-principle.md)

- What is the interface segregation principle?
- What is the difference between this and single responsibility?
- How do you split a fat interface in a live project?
- Is a generic repository against this principle?
- Where do you see this principle in .NET?
- Do default interface methods in C# 8 solve this problem?
- Can you split interfaces too much?

### [Dependency inversion principle](../11-design-architecture/dependency-inversion-principle.md)

- What is the dependency inversion principle?
- What is the difference between DIP, IoC and DI?
- Where should the interface live?
- Do you need an interface for every class?
- What is a leaky abstraction?
- How would you bring this principle into an old .NET Framework app?
- How do you do this in Angular?

### [DRY, KISS and YAGNI](../11-design-architecture/dry-kiss-and-yagni.md)

- What is DRY?
- When is repeated code acceptable?
- What is KISS? Give an example from your work.
- What is YAGNI?
- What should you still plan early?
- Do these rules conflict with SOLID?
- How do you avoid writing the same validation in Angular and .NET?

### [Design patterns overview](../11-design-architecture/design-patterns-overview.md)

- What is a design pattern?
- What are the types of design patterns?
- Which design patterns have you used in your project?
- Which patterns do you see inside .NET?
- What is the difference between Decorator, Proxy and Adapter?
- What is the difference between Strategy and State?
- When should you not use a design pattern?
- What is an anti-pattern? Give some examples.
- What is the Template Method pattern? How is it different from Strategy?
- What are the Command and Chain of Responsibility patterns?

### [Singleton](../11-design-architecture/singleton.md)

- What is the singleton pattern?
- How do you make a singleton thread-safe?
- Why do we check for null two times in double-checked locking?
- What is the difference between a singleton and a static class?
- Is singleton an anti-pattern?
- How can a singleton be broken?
- Is a singleton shared between servers?
- Can you use DbContext or HttpClient as a singleton?
- How do singletons work in Angular?

### [Factory, Abstract Factory and Builder](../11-design-architecture/factory-abstract-factory-and-builder.md)

- What is the factory pattern, and why do we use it?
- What is the difference between Factory Method and Abstract Factory?
- Give a real example of Abstract Factory in .NET.
- What is the builder pattern, and when do you use it?
- What is the difference between Factory and Builder?
- How do you use a factory with dependency injection?
- What is the difference between Factory and Strategy?
- What is a static factory method?

### [Strategy and Observer](../11-design-architecture/strategy-and-observer.md)

- What is the Strategy pattern? Give an example from your project.
- How do you remove a big switch statement with Strategy and DI?
- What is the difference between Strategy and State?
- What is the Observer pattern, and where is it in .NET?
- How can events cause a memory leak?
- What happens if one event handler throws an exception?
- When would you use a message queue in place of events?

### [Decorator, Adapter and Facade](../11-design-architecture/decorator-adapter-and-facade.md)

- What is the Decorator pattern? Give a .NET example.
- Why use a decorator and not inheritance?
- What is the Adapter pattern? Where did you use it?
- What is the Facade pattern?
- What is the difference between Decorator, Adapter, Facade and Proxy?
- How would you add caching and logging to a service without changing it?

### [Mediator and CQRS](../11-design-architecture/mediator-and-cqrs.md)

- What is CQRS, and why would you use it?
- What is the Mediator pattern? What does MediatR do?
- Are CQRS and MediatR the same?
- What are pipeline behaviours?
- What is eventual consistency in CQRS, and how do you handle it on the screen?
- What is event sourcing? Is it part of CQRS?
- When would you not use CQRS?

### [Layered, clean and onion architecture](../11-design-architecture/layered-clean-and-onion-architecture.md)

- Explain the architecture of your current project.
- What is the difference between a layer and a tier?
- What is clean architecture?
- What is the difference between onion, clean and hexagonal architecture?
- What is wrong with traditional layered architecture?
- Do you need the repository pattern with EF Core in clean architecture?
- What is vertical slice architecture?
- When is clean architecture too much?

### [Domain-driven design basics](../11-design-architecture/domain-driven-design-basics.md)

- What is domain-driven design?
- What is a bounded context?
- What is the difference between an entity and a value object?
- What is an aggregate and an aggregate root?
- What is an anemic domain model? Is it bad?
- What are domain events? How are they different from integration events?
- When would you not use DDD?

### [Monolith vs microservices](../11-design-architecture/monolith-vs-microservices.md)

- What is the difference between a monolith and microservices?
- When would you choose a monolith?
- What is a modular monolith?
- How do microservices talk to each other?
- How do you handle a transaction across services?
- Why should each service have its own database? How do you show data from two services?
- How would you split an old monolith into microservices?
- What is a distributed monolith?

### [Messaging and the outbox pattern](../11-design-architecture/messaging-and-the-outbox-pattern.md)

- Why would you use a message queue?
- What is the difference between a queue and a topic?
- What is the dual write problem?
- Explain the outbox pattern.
- What is an idempotent consumer? How do you build one?
- What is a dead-letter queue, and what do you do with it?
- How do you keep messages in order?
- Azure Service Bus, Storage Queues, Event Hubs or Event Grid: which one would you choose?

### [Event-driven design and sagas](../11-design-architecture/event-driven-design-and-sagas.md)

- What is event-driven architecture?
- What is the saga pattern?
- What is the difference between orchestration and choreography?
- Why not use a distributed transaction (two-phase commit)?
- What is eventual consistency? How do you explain it to a business user?
- What should an event contain? How do you change it later?
- How do you handle a step that never answers?

### [API gateway and backend for frontend](../11-design-architecture/api-gateway-and-backend-for-frontend.md)

- What is an API gateway, and what does it do?
- What is the backend for frontend pattern?
- What is the difference between an API gateway and a BFF?
- How does a BFF make an Angular login safer?
- If the gateway checks the token, do the services need to check it too?
- What are the drawbacks of an API gateway?
- Azure API Management, YARP, Application Gateway or Front Door: which one would you use?
- How can a gateway help you move an old .NET Framework app?

## Part 12. Cloud, DevOps and deployment

### [Git: branching, merge vs rebase, pull requests](../12-cloud-devops/git-branching-merge-vs-rebase-pull-requests.md)

- What is the difference between git merge and git rebase?
- When should you not rebase?
- How do you solve a merge conflict?
- What branching strategies do you know?
- What is the difference between git fetch and git pull?
- What is the difference between git reset and git revert?
- What makes a good pull request?
- What are squash merge and cherry-pick?
- You committed a password by mistake. What do you do?
- What is git stash, and when do you use it?

### [CI/CD concepts](../12-cloud-devops/ci-cd-concepts.md)

- What is the difference between continuous integration, delivery and deployment?
- Explain the CI/CD pipeline in your project.
- Why should you build once and deploy the same artifact everywhere?
- What are blue-green, canary and rolling deployments?
- How do you handle database changes in CI/CD?
- How do you roll back a bad release?
- How do you keep secrets safe in a pipeline?
- The pipeline takes 40 minutes. How do you make it faster?
- How do you know your CI/CD is good?

### [Azure DevOps: Boards and Repos](../12-cloud-devops/azure-devops-boards-and-repos.md)

- What is Azure DevOps, and which parts have you used?
- What are the work item types, and how do they connect?
- What are branch policies, and which ones do you use?
- What merge types does Azure Repos offer when you complete a PR?
- How do you run a build on every pull request in Azure Repos?
- How do you trace a production bug back to the code change?
- How do you plan a sprint in Azure Boards?
- What is the difference between Git and TFVC in Azure Repos?

### [Azure DevOps: YAML and classic pipelines](../12-cloud-devops/azure-devops-yaml-and-classic-pipelines.md)

- What is the difference between YAML and classic pipelines?
- Explain stages, jobs, steps and tasks.
- What are Microsoft-hosted and self-hosted agents? When do you use each?
- What are the three ways to write a variable in YAML?
- How do you run a step only for the main branch?
- How do you use secrets in a pipeline?
- How do you share pipeline code across many projects?
- How do you move a classic pipeline to YAML?
- A pipeline works for you locally but fails on the agent. How do you debug it?

### [Azure DevOps: Artifacts, environments and approvals](../12-cloud-devops/azure-devops-artifacts-environments-and-approvals.md)

- What is Azure Artifacts, and why use it?
- What is the difference between a pipeline artifact and an Azure Artifacts package?
- What is an upstream source? Why does it help?
- Can you change a package after you publish it?
- What is an environment in Azure Pipelines?
- How do you add an approval before production in YAML?
- What is a deployment job? How is it different from a normal job?
- How do you keep different settings for Test and Production?
- How do you deploy with no downtime, using Azure DevOps and App Service?

### [GitHub Actions](../12-cloud-devops/github-actions.md)

- What is GitHub Actions, and what are its main parts?
- How is GitHub Actions different from Azure Pipelines?
- Which events can start a workflow?
- How do you pass data between jobs?
- How do you keep secrets safe in GitHub Actions?
- How do you add an approval before production?
- How do you reuse workflow code?
- What is a matrix strategy?
- Is it safe to use any action from the marketplace?

### [Docker for .NET and Angular apps](../12-cloud-devops/docker-for-dotnet-and-angular-apps.md)

- What is the difference between an image and a container?
- How is a container different from a virtual machine?
- What is a multi-stage build, and why use it?
- Why do you copy the csproj file first, and the code later?
- How do you pass configuration and secrets to a container?
- How do containers talk to each other?
- What is the difference between CMD and ENTRYPOINT?
- How do you make a Docker image smaller and safer?
- Can you put a .NET Framework 4.x app in Docker?
- A container stops right after it starts. How do you debug it?

### [Kubernetes basics](../12-cloud-devops/kubernetes-basics.md)

- What is Kubernetes, and why do we need it when we have Docker?
- What is the difference between a pod, a Deployment and a Service?
- What are liveness, readiness and startup probes?
- How does Kubernetes update an app with no downtime?
- What are requests and limits?
- How do you manage configuration and secrets in Kubernetes?
- What types of Services are there, and what is an Ingress?
- A pod is not running. How do you find the reason?
- What must change in a .NET app before it runs on Kubernetes?
- When would you choose AKS, and when App Service or Container Apps?

### [Azure App Service](../12-cloud-devops/azure-app-service.md)

- What is Azure App Service, and why use it instead of a virtual machine?
- What is an App Service plan?
- What is the difference between scale up and scale out?
- What are deployment slots, and how does a swap work?
- What is a slot setting, also called a sticky setting?
- The first request is slow after some idle time. Why, and how do you fix it?
- How do you find the cause of a 500 error or high CPU in App Service?
- How do you secure an App Service app?

### [Azure Functions](../12-cloud-devops/azure-functions.md)

- What is Azure Functions, and when would you use it?
- What is the difference between a trigger and a binding?
- What is a cold start, and how do you reduce it?
- What is the difference between the in-process and isolated worker models?
- What happens when a queue-triggered function throws an exception?
- What are Durable Functions?
- How do you secure an HTTP-triggered function?
- A function floods the database during a peak. What do you do?

### [Azure SQL, Blob Storage and Table Storage](../12-cloud-devops/azure-sql-blob-storage-and-table-storage.md)

- What is the difference between Azure SQL Database, Managed Instance and SQL Server on a VM?
- What are DTU and vCore?
- How do you handle short connection errors in Azure SQL?
- How do backups and disaster recovery work in Azure SQL?
- Where do you store uploaded files: in SQL Server or in Blob Storage?
- What is a SAS token, and how do you use it safely?
- What are the blob access tiers?
- What is Table Storage, and how do you choose the PartitionKey and RowKey?

### [Key Vault and managed identity](../12-cloud-devops/key-vault-and-managed-identity.md)

- Where do you store secrets in your application?
- What is a managed identity, and why is it better than a client secret?
- What is the difference between system-assigned and user-assigned identity?
- What does DefaultAzureCredential do?
- How do you control access to Key Vault?
- How do you change a secret without downtime?
- What are soft delete and purge protection?
- Key Vault returns 429 errors. What is wrong?

### [Service Bus and Event Grid](../12-cloud-devops/service-bus-and-event-grid.md)

- What is the difference between Service Bus, Event Grid and Event Hubs?
- What is the difference between a queue and a topic?
- What is the difference between peek-lock and receive-and-delete?
- How do you handle duplicate messages?
- How do you keep messages in order?
- What is a dead-letter queue, and what do you do with it?
- The database save works, but sending the message fails. How do you fix this?
- When would you use Storage queues instead of Service Bus?

### [Application Insights and Azure Monitor](../12-cloud-devops/application-insights-and-azure-monitor.md)

- What is Application Insights, and how is it different from Azure Monitor?
- A page is slow in production. How do you find the cause?
- How do you trace one request across many services?
- What is sampling, and why do my numbers look wrong?
- My ILogger information logs do not show in Application Insights. Why?
- Which alerts do you set for a production API?
- How do you track business events, such as "coupon used"?
- Why did the industry move to OpenTelemetry?

### [Microsoft Entra ID for apps](../12-cloud-devops/microsoft-entra-id-for-apps.md)

- What is Microsoft Entra ID, and how is it different from on-premises Active Directory?
- What is the difference between OAuth 2.0 and OpenID Connect?
- What is the difference between an app registration and an enterprise application?
- What is the difference between delegated and application permissions?
- How does your API validate a token from Entra ID?
- How do you handle roles: app roles or groups?
- API A must call API B for the same user. How?
- How do you let customers sign in, not only employees?

### [Azure basics: subscriptions, resource groups, regions and cost](../12-cloud-devops/azure-basics-subscriptions-resource-groups-regions-and-cost.md)

- What is the difference between a tenant, a subscription and a resource group?
- How do you decide what goes in one resource group?
- What is the difference between a region, an availability zone and a region pair?
- How do you choose a region?
- What are IaaS, PaaS and SaaS? Give Azure examples.
- How do you control and reduce Azure cost?
- What is the difference between Azure RBAC, Azure Policy and resource locks?
- Why use infrastructure as code instead of the portal?
- What is the difference between stopping and deallocating a virtual machine?

## Part 13. Security

### [OWASP top 10 with .NET and Angular fixes](../13-security/owasp-top-10-with-dotnet-and-angular-fixes.md)

- What is the OWASP Top 10?
- What is broken access control, and how do you prevent it?
- How do you prevent injection attacks in .NET?
- What are software supply chain failures?
- What is security misconfiguration? Give examples.
- What is SSRF?
- How do you handle security in your daily work?

### [Authentication vs authorization](../13-security/authentication-vs-authorization.md)

- What is the difference between authentication and authorization?
- What is the difference between 401 and 403?
- What is role-based vs policy-based authorization?
- What is a ClaimsPrincipal?
- Is hiding a button in Angular enough?
- What are the common ways to authenticate users?
- How do you secure all endpoints by default?
- A user changes the id in the URL and sees another user's record. What is wrong?
- Roles are in the token, and an admin removes a role. When does it take effect?

### [JWT in depth](../13-security/jwt-in-depth.md)

- What is a JWT and what is inside it?
- How does the API validate a token?
- How do you log out or revoke a JWT?
- What is a refresh token?
- Where should an Angular app keep the token?
- HS256 or RS256?
- What attacks on JWT do you know?
- JWT or server-side session?

### [OAuth 2.0 and OpenID Connect flows](../13-security/oauth-2-0-and-openid-connect-flows.md)

- What is the difference between OAuth 2.0 and OpenID Connect?
- Explain the authorization code flow with PKCE.
- What is the client credentials flow?
- What are access, ID and refresh tokens?
- What are `state`, `nonce` and the redirect URI for?
- Why is the implicit flow not used now?
- What is single sign-on, and how does OIDC give it?

### [Password hashing and Identity](../13-security/password-hashing-and-identity.md)

- How should you store passwords?
- What is the difference between hashing and encryption?
- What is a salt, and does it need to be secret?
- Why not SHA-256?
- What does ASP.NET Core Identity give you?
- How do you stop password guessing?
- How should password reset work?

### [Secrets management](../13-security/secrets-management.md)

- Where do you keep connection strings and API keys?
- A secret was pushed to Git. What do you do?
- What is a managed identity?
- Can Angular keep a secret?
- How do you rotate a secret without downtime?
- How do you handle secrets in Azure DevOps pipelines?
- What is least privilege for secrets?

### [XSS, CSRF and CORS across the stack](../13-security/xss-csrf-and-cors-across-the-stack.md)

- What is XSS and how do you prevent it?
- What is CSRF and how do you prevent it?
- What is CORS?
- Why is "allow any origin" risky?
- How does Angular protect you, and where does it not?
- What do `HttpOnly`, `Secure` and `SameSite` mean?
- An interviewer shows a CORS error. How do you debug it?

### [SQL injection](../13-security/sql-injection.md)

- What is SQL injection and how do you prevent it?
- Do stored procedures prevent SQL injection?
- Does Entity Framework protect you fully?
- What is second-order SQL injection?
- Besides parameters, what else limits damage?
- How do you find injection bugs in an old code base?
- How do you write a safe search with many optional filters?
- What about `LIKE` searches?

### [HTTPS, TLS, HSTS and security headers](../13-security/https-tls-hsts-and-security-headers.md)

- How does HTTPS work?
- What is HSTS?
- Is redirecting HTTP to HTTPS enough for an API?
- Which security headers do you set?
- What is a content security policy?
- A call to another service fails with a TLS error. How do you check?
- What happens during a TLS handshake?
- A certificate expires tonight. How do you avoid this next time?

### [Protecting personal data](../13-security/protecting-personal-data.md)

- How do you protect personal data in your application?
- What is the difference between encryption in transit and at rest?
- What is Always Encrypted?
- How do you handle production data in test environments?
- A user asks you to delete their data. What happens?
- What should never appear in logs?
- What do you do if you find a data leak?

## Part 14. Performance and production troubleshooting

### ["The API is slow"](../14-troubleshooting/the-api-is-slow.md)

- Users say the API is slow. What is your first step?
- It is slow only for one customer. Why?
- It is slow only after a deployment or restart. Why?
- Why is P95 better than the average?
- Will making the code async make this request faster?
- Would you add more servers?
- How do you stop this from happening again?
- The API is slow and you have only the old .NET Framework 4.6.1 app with no tracing. What do you do?
- You see "timeout expired prior to obtaining a connection from the pool". What does it mean?

### [Memory leak in a .NET app](../14-troubleshooting/memory-leak-in-a-dotnet-app.md)

- How can .NET leak memory with a garbage collector?
- What is a GC root?
- What are generations?
- Should you call `GC.Collect()`?
- How is a socket problem different from a memory leak?
- How do you protect users while you investigate?
- The managed heap is flat, but process memory grows. What next?

### [High CPU and thread pool starvation](../14-troubleshooting/high-cpu-and-thread-pool-starvation.md)

- CPU is at 100%. What do you do?
- What is thread pool starvation?
- Why is `.Result` bad on a server?
- Does `Task.Run` help in an API?
- Would you raise the minimum thread count?
- Can garbage collection cause high CPU?
- A .NET Framework 4.6.1 app hangs under load, but CPU is low. What do you suspect?

### [Deadlocks in code and in the database](../14-troubleshooting/deadlocks-in-code-and-in-the-database.md)

- What is a deadlock?
- What does SQL Server do with a deadlock?
- How do you prevent database deadlocks?
- Why does `.Result` deadlock in classic ASP.NET?
- How do you find a `lock` deadlock in .NET?
- What should you never lock on?
- A deadlock appears only in one stored procedure that reads and then updates. Why?

### [A slow SQL query in production](../14-troubleshooting/a-slow-sql-query-in-production.md)

- A query was fast yesterday and is slow today. Why?
- What is the difference between a seek and a scan?
- The query is fast in SSMS but slow from the app. Why?
- Can you just add the index SSMS suggests?
- How do you know your fix worked?
- Would you use `NOLOCK` to speed it up?
- A report over 50 million rows is slow. What options do you have?
- An Entity Framework query is slow but its SQL looks strange. What do you check?

### [A slow Angular page and a large bundle](../14-troubleshooting/a-slow-angular-page-and-a-large-bundle.md)

- The page takes 8 seconds to open. What do you do first?
- What does lazy loading do?
- How is `@defer` different from lazy routes?
- When does `OnPush` check a component?
- Why is a method call in a template a problem?
- What are Core Web Vitals?
- Would server-side rendering fix a slow page?
- The page is fine at first and gets slower after an hour of use. Why?
- An old AngularJS screen with 3,000 rows is slow. What would you do?

### [Diagnostic tools](../14-troubleshooting/diagnostic-tools.md)

- How do you debug a problem you cannot reproduce?
- What is structured logging?
- What is a correlation ID?
- When do you take a dump?
- Metrics, logs and traces: how do they differ?
- What would you alert on?
- The app pool keeps recycling in production. How do you find why?

### [Caching to reduce load](../14-troubleshooting/caching-to-reduce-load.md)

- When should you cache?
- What is cache-aside?
- How can a removed key still end up stale?
- In-memory or Redis?
- What is a cache stampede?
- Redis is down. What happens?
- What goes into a cache key?
- Users see old prices for some requests and new prices for others. Why?

### [Handling a production incident](../14-troubleshooting/handling-a-production-incident.md)

- Production is down. What do you do in the first ten minutes?
- Roll back or fix forward?
- Nothing was released, but it broke. Where do you look?
- How do you communicate during an incident?
- Tell me about an incident you handled.
- Would you fix data directly in production?
- The data is wrong for some customers, but nothing is down. Is it an incident?

### [Writing a postmortem](../14-troubleshooting/writing-a-postmortem.md)

- What is a blameless postmortem?
- What goes into a postmortem?
- What is the difference between root cause and trigger?
- How do you make sure actions get done?
- What actions would you prefer?
- A manager wants a name in the report. What do you say?

## Part 15. System design

### [How to run a design round](../15-system-design/how-to-run-a-design-round.md)

- How do you start a design question?
- How do you estimate traffic?
- Why did you choose SQL Server?
- Your design has a single point of failure. Where?
- How would you scale this 10 times?
- You do not know a technology they mention. What do you say?
- The interviewer says, "Design it for your current .NET Framework app." What changes?

### [Building blocks: load balancers and CDN](../15-system-design/building-blocks-load-balancers-and-cdn.md)

- What does a load balancer do?
- What is the difference between layer 4 and layer 7?
- What are sticky sessions, and why avoid them?
- Your app works on one server but fails on two. Why?
- What is a CDN and when do you use it?
- Users see the old Angular app after a release. What do you check?

### [Building blocks: caches and queues](../15-system-design/building-blocks-caches-and-queues.md)

- What data should you cache?
- In-memory cache or Redis?
- How do you keep the cache and database in step?
- What is a cache stampede?
- When do you use a queue?
- A message is processed twice. What do you do?

### [Databases at scale: replication and sharding](../15-system-design/databases-at-scale-replication-and-sharding.md)

- What is the difference between replication and sharding?
- What is replication lag?
- Synchronous or asynchronous replication?
- How do you choose a shard key?
- What gets harder after sharding?
- Your database CPU is high. Do you shard?

### [Databases at scale: CAP and consistency](../15-system-design/databases-at-scale-cap-and-consistency.md)

- Explain the CAP theorem.
- What is eventual consistency?
- CP or AP for seat booking?
- ACID consistency and CAP consistency: same thing?
- How do you keep data right across two services?
- Optimistic or pessimistic concurrency?

### [Design a URL shortener](../15-system-design/design-a-url-shortener.md)

- How do you generate the short code?
- 301 or 302?
- How do you make reads fast?
- What if two servers pick the same code?
- How would you shard it?
- How do you stop abuse?
- A product owner wants one short code per long URL. What changes?

### [Design a rate limiter](../15-system-design/design-a-rate-limiter.md)

- Which algorithm would you use?
- What is the edge problem in a fixed window?
- How do you limit across 10 servers?
- Where should the limiter sit?
- Redis is down. Allow or block?
- What do you limit by?
- How is rate limiting different from throttling and quotas?
- A customer says they are blocked although they are under the limit. How do you check?

### [Design a notification service](../15-system-design/design-a-notification-service.md)

- Why use a queue?
- Can you guarantee a message is sent exactly once?
- How do you stop a marketing blast from delaying OTPs?
- The email provider is down for an hour. What happens?
- How do you add a new channel, such as WhatsApp?
- How do you handle a million recipients for one message?
- A bug sends the same email to 50,000 users again. How do you limit the damage and prevent it?

### [Design e-commerce orders](../15-system-design/design-e-commerce-orders.md)

- How do you stop overselling?
- What is an idempotency key?
- Payment succeeded but your server crashed. What now?
- What is the outbox pattern?
- Would you start with microservices?
- How do you handle a flash sale?
- How does cancellation work?
- Your existing system is a .NET Framework 4.6.1 monolith. How would you add these safeguards?

### [Design file storage](../15-system-design/design-file-storage.md)

- Why not store files in SQL Server?
- What is a SAS link?
- How do you upload a 2 GB file?
- How do you scan for viruses?
- How do you make downloads fast worldwide?
- The row exists but the blob is missing. How?
- Old files are rarely read but cost money. What do you do?
- How do you keep one customer's files away from another?

### [Design a leave and attendance system](../15-system-design/design-a-leave-and-attendance-system.md)

- Why a ledger and not a balance column?
- Two requests arrive at the same moment. What happens?
- How do you handle rules that differ by company?
- A biometric device was offline for a day. What happens?
- How do you handle night shifts and time zones?
- A monthly job ran twice. How do you protect the data?
- HR changes a holiday after leave was approved. What happens?
- How would you make the monthly report fast?

### [Design ticket booking](../15-system-design/design-ticket-booking.md)

- How do you stop double booking?
- How does a seat hold expire?
- Optimistic or pessimistic locking?
- Payment arrives after the hold expired. What do you do?
- Would you use Redis for holds?
- How do you handle 50,000 users at once?
- Two users each select seats A1 and A2 in opposite order. What can go wrong?

### [Design a chat app](../15-system-design/design-a-chat-app.md)

- How does a message reach the other person?
- Why WebSockets and not polling?
- How do you keep messages in order?
- How do you avoid duplicate messages?
- How would you handle a group of 5,000 members?
- How do you show who is online?
- When would you leave SQL Server?
- A user has a phone and a laptop. How do both stay in step?

### [LLD: parking lot](../15-system-design/lld-parking-lot.md)

- What are the main classes and interfaces?
- Which design patterns did you use?
- How do you stop two cars getting one spot?
- How do you add weekend pricing?
- How do you add electric charging spots?
- The program restarts. What happens to open tickets?
- A truck needs two adjacent car spots. How does the design change?

### [LLD: library management](../15-system-design/lld-library-management.md)

- What are the main classes?
- Why separate `Book` and `BookCopy`?
- Where do borrowing rules live?
- Two librarians lend the same copy at once. What happens?
- How do you calculate a fine?
- How would you add notifications?
- How would you allow renewal?

### [LLD: elevator](../15-system-design/lld-elevator.md)

- What classes would you create?
- Which scheduling method did you use?
- Why an interface for the scheduler?
- How do you handle button presses at the same time?
- One lift breaks. What happens?
- How would you add a VIP or emergency priority?
- How would you change the design so a lift stops only for calls in its direction?

### [LLD: splitting expenses](../15-system-design/lld-splitting-expenses.md)

- How do you store money?
- How do you split 100 rupees among 3?
- How are balances worked out?
- How do you reduce the number of payments?
- Someone edits an old expense. What happens?
- How do you add a new split type?
- A user leaves the group with a balance. What should happen?

### [LLD: vending machine](../15-system-design/lld-vending-machine.md)

- What are the main classes?
- When do you use the State pattern?
- Two people use the machine at once. Can that happen?
- How would you test it?

## Part 16. Coding round in C#

### [How to approach a problem](../16-coding-round/how-to-approach-a-problem.md)

- What do you do first when you get a coding problem?
- What if you only know a slow solution?
- What do you do when you are stuck?
- How do you test your code without running it?
- Can you use built-in methods and LINQ?
- What do you do if the interviewer gives a hint?
- How do you handle a coding round on an online editor with tests?
- What if you have seen the problem before?
- How do you practise for coding rounds?

### [Time and space complexity](../16-coding-round/time-and-space-complexity.md)

- What is Big O?
- What is the difference between best, average and worst case?
- What is amortised O(1)?
- What is the cost of recursion in memory?
- How do you find the cost of two loops?
- Does LINQ change the cost?
- A solution is O(n). Why can it still be slow?
- What is a time and space trade-off?
- What is the cost of searching with a database index?
- How do you state space cost for a sorted copy?
- What is the cost of adding to the middle of a sorted list?

### [Arrays and strings](../16-coding-round/arrays-and-strings.md)

- Why are strings immutable in .NET, and why does it matter in a loop?
- When do you use an array and when a `List<T>`?
- What does "in place" mean?
- What does `ref` change when you pass an array to a method?

### [Hashing and dictionaries](../16-coding-round/hashing-and-dictionaries.md)

- How does a dictionary find a key?
- What must you do when you use your own class as a key?
- When is `ConcurrentDictionary` needed?
- How would you count words in a large text file?

### [Two pointers and sliding window](../16-coding-round/two-pointers-and-sliding-window.md)

- How do you know a problem fits a sliding window?
- Why is a while loop inside a for loop still O(n)?
- Two pointers or a dictionary for a pair sum?

### [Stacks and queues](../16-coding-round/stacks-and-queues.md)

- Stack memory and `Stack<T>`: are they the same?
- Where do queues appear in real projects?
- What is `PriorityQueue` and when did .NET add it?
- How do you design a simple job queue in a web API?

### [Linked lists](../16-coding-round/linked-lists.md)

- When is a linked list better than a `List<T>`?
- Why is `LinkedList<T>` used in an LRU cache?
- What are the common pointer mistakes?
- Why do interviewers like linked list problems?

### [Trees and graphs](../16-coding-round/trees-and-graphs.md)

- DFS or BFS: how do you choose?
- How do you store a graph in code?
- Why can tree code fail on real data?

### [Recursion and simple dynamic programming](../16-coding-round/recursion-and-simple-dynamic-programming.md)

- What two parts does every recursion need?
- What is memoization?
- When does a greedy choice work?
- Where have you used recursion at work?

### [Sorting and searching](../16-coding-round/sorting-and-searching.md)

- What is a stable sort and when does it matter?
- How do you sort your own objects?
- Where should sorting happen for a large table?
- Can you write quicksort in words?

## Part 17. Behavioural, managerial and HR rounds

### [Agile and Scrum](../17-behavioural/agile-and-scrum.md)

- What happens in your sprint?
- What are story points?
- What is velocity, and can you compare teams with it?
- What is the difference between Definition of Done and acceptance criteria?
- An urgent bug arrives mid sprint. What do you do?
- Scrum or Kanban, what is the difference?
- What is done in a retrospective?
- A story is not finished when the sprint ends. What happens?

## Part 18. Tech lead and architect rounds

### [What changes in a lead-level interview](../18-lead-architect/what-changes-in-a-lead-level-interview.md)

- How is your day different as a lead?
- How do you delegate?
- How do you keep quality when the team is under pressure?
- How do you resolve a fight over code style?
- Why should we hire you as a lead if you have not had the title?

### [Code reviews and coding standards](../18-lead-architect/code-reviews-and-coding-standards.md)

- What do you look for in a code review?
- How big should a pull request be?
- How do you give feedback without upsetting people?
- The author disagrees with your comment. What do you do?
- How do you set coding standards for a team?
- Reviews are slow. How do you fix it?
- Can AI tools replace code review?

### [Mentoring and hiring](../18-lead-architect/mentoring-and-hiring.md)

- How do you help a junior who is stuck?
- How do you give feedback on a poor pull request?
- How do you hire for attitude and skill?
- A strong candidate does not know Angular well. Do you hire?
- How do you deal with a team member who is not improving?
- How do you share knowledge so it is not stuck with one person?

### [Estimation and planning](../18-lead-architect/estimation-and-planning.md)

- How do you estimate a task?
- What are story points, and why not hours?
- A manager wants the work in half the time. What do you say?
- Your estimate was wrong. What do you do?
- How do you plan a sprint?
- How do you estimate a migration from .NET Framework to modern .NET?
- How do you estimate with many unknowns?
- How do you handle work that depends on another team?
- What is the difference between a Sprint goal and a list of tickets?
- How much buffer do you keep?
- How do you estimate a bug?

### [Leading through a production incident](../18-lead-architect/leading-through-a-production-incident.md)

- What is the first thing you do?
- Roll back or fix forward?
- How do you write a status update?
- A senior developer keeps changing things without telling anyone. What do you do?
- How do you stop it happening again?
- How do you handle a client who is angry on the call?

### [Technical decisions and ADRs](../18-lead-architect/technical-decisions-and-adrs.md)

- What is an ADR?
- Which decisions need an ADR?
- How do you decide when the team disagrees?
- A past decision turned out wrong. What now?
- How do you make a decision with little information?
- How do you get others to follow a decision?
- How do you compare two options fairly?
- What makes an ADR useful after two years?
- How do you handle a decision made above you that you think is wrong?
- Who approves an ADR?

### [Talking with managers, clients and other teams](../18-lead-architect/talking-with-managers-clients-and-other-teams.md)

- The client wants a change late in the sprint. What do you do?
- How do you explain technical debt to a manager?
- You made a mistake that the client noticed. What do you say?
- Two stakeholders want opposite things. What do you do?
- How do you work with a team in another time zone?

### [Presenting a system you built](../18-lead-architect/presenting-a-system-you-built.md)

- Why this architecture and not something simpler?
- What happens if the worker processes a message twice?
- Where is the bottleneck?
- What would you do differently?
- How did you secure the download link?

### [Choosing technology](../18-lead-architect/choosing-technology.md)

- SQL or NoSQL for a new module?
- Should we rewrite this .NET Framework app in modern .NET?
- How do you run a proof of concept?
- A developer wants to add a new library. What do you check?
- How do you say no to a popular tool?
- How do you decide between a modular monolith and microservices?
- NgRx or a service with signals for state?
- App Service, containers or Azure Functions?

### [Using AI coding assistants at work](../18-lead-architect/using-ai-coding-assistants-at-work.md)

- How do you use AI tools in your daily work?
- What risks do these tools bring?
- How do you review AI-written code?
- What data should you never give to such a tool?
- As a lead, how would you bring these tools into a team?
- How do you write a good request to the tool?
- What changes with tools that edit many files or run commands?
- Where have these tools not helped you?

## Part 19. Versions and what's new

### [How to answer "what's new" questions](../19-versions/how-to-answer-what-s-new-questions.md)

- What is new in the latest .NET?
- You work on an old version. How do you stay current?
- What if you do not know the feature they ask about?
- What is new in the latest Angular?
- Which new feature would you not use yet?
- How would you convince your team to upgrade?
- Where do you read about new features?

### [.NET Framework 1.0 to 4.8.1 timeline](../19-versions/dotnet-framework-1-0-to-4-8-1-timeline.md)

- What is the difference between the Framework version and the CLR version?
- If a server has 4.8, will an app built for 4.6.1 run?
- How do you find the installed 4.x version on a server?
- Why does IIS show v4.0 when 4.8 is installed?
- Is .NET Framework 4.8 going away soon?
- What arrived in .NET Framework 3.0?
- Why is 4.6.2 worth knowing right now?

### [.NET Framework 4.5 to 4.8: what changed](../19-versions/dotnet-framework-4-5-to-4-8-what-changed.md)

- How would you move an app from 4.6.1 to 4.8?
- Why did some apps fail to call APIs that need TLS 1.2?
- Does upgrading to 4.8 give you new C# features?
- What is the difference between `targetFramework` in `compilation` and in `httpRuntime`?
- Why is `QueueBackgroundWorkItem` not enough for payments?
- What could break when you move from 4.6.1 to 4.8?
- What is binding redirect trouble?

### [.NET Core 1.0 to 3.1](../19-versions/dotnet-core-1-0-to-3-1.md)

- Why did Microsoft create .NET Core?
- What did the Framework have that .NET Core did not?
- What is .NET Standard, and do you need it today?
- Why use `IHttpClientFactory`?
- What changed with JSON in 3.0?
- What is Kestrel, and why put a proxy in front?
- What is a Worker Service?

### [.NET 5](../19-versions/dotnet-5.md)

- Why is there no .NET Core 4?
- What is a record?
- Should a team still run .NET 5?
- What is a split query, and when does it hurt?
- Why did string comparison change for some apps in .NET 5?
- What was new in Entity Framework Core 5?
- Can a .NET 5 app share code with a .NET Framework app?
- You still have a .NET 5 service. Plan the upgrade.

### [.NET 6](../19-versions/dotnet-6.md)

- Where did `Startup.cs` go?
- Minimal API or controllers?
- What is a temporal table?
- What problem does `DateOnly` solve?
- What are global using directives?
- What is a migration bundle?
- How do you keep minimal API code tidy?
- What is Hot Reload, and what can it not do?

### [.NET 7](../19-versions/dotnet-7.md)

- What do `ExecuteUpdate` and `ExecuteDelete` solve?
- What is rate limiting?
- Why would a team skip .NET 7?
- When is `ExecuteUpdate` the wrong choice?
- What is output caching?
- What is an endpoint filter?
- A connection stopped working after an EF Core 7 upgrade. Why?
- What does Native AOT give and what does it cost?

### [.NET 8](../19-versions/dotnet-8.md)

- What are keyed services?
- What does `IExceptionHandler` do?
- Your app is on .NET 8. What now?
- Why did my container stop answering after moving to .NET 8?
- What is a primary constructor on a class?
- EF Core 8 broke a `Contains` query on an old database. What happened?
- What are frozen collections?
- How would you test code that depends on today's date?

### [.NET 9](../19-versions/dotnet-9.md)

- What problem does `HybridCache` solve?
- Where did Swagger go in new projects?
- Why use version 7 GUIDs?
- Why is `BinaryFormatter` dangerous?
- What does `Task.WhenEach` change?
- What changed in `lock` with C# 13?
- How would you move from .NET 9 to .NET 10?
- What did LINQ gain in .NET 9?

### [.NET 10](../19-versions/dotnet-10.md)

- Why pick .NET 10 over .NET 11?
- What are extension members?
- What are named query filters for?
- What is a file-based app?
- How do you write a left join in LINQ now?
- What does the `field` keyword give you?
- What is passkey support in Identity?
- What would make you delay a move to .NET 10?

### [.NET 11](../19-versions/dotnet-11.md)

- What is a union type?
- What is a closed hierarchy?
- What should you check before upgrading to .NET 11?
- What is runtime async?
- What is new for CSRF protection?
- What changes for SQL Server users of EF Core 11?
- Would you use unions in a public library today?

### [C# versions timeline](../19-versions/csharp-versions-timeline.md)

- Which C# version does your project use?
- Which C# version added `async` and `await`?
- Which version added LINQ?
- Which version added records, and why do they matter?
- What is the difference between a compiler feature and a runtime feature?
- Your library is used by Framework and .NET 10 apps. Which features can you use?
- Why did C# add nullable reference types so late?
- Which three versions changed daily work the most?

### [C# 2 to 6](../19-versions/csharp-2-to-6.md)

- What did generics fix?
- What are extension methods?
- What does `nameof` give you?
- What is deferred execution?
- What is the danger of optional parameters in a shared library?
- When would you use `dynamic`?
- What is an exception filter, and why is it better than catch and rethrow?

### [C# 7.x](../19-versions/csharp-7-x.md)

- Tuple or a class: when do you use which?
- What does `async Main` help with?
- What can you not use on C# 7.3?
- What is the difference between `Tuple<T1,T2>` and `(T1, T2)`?
- What is pattern matching with `when`?
- What does `private protected` mean?
- What is `out var`, and why is it nicer?
- Why is a local function sometimes better than a lambda?

### [C# 8 to 10](../19-versions/csharp-8-to-10.md)

- What do nullable reference types do?
- What is the difference between a class and a record?
- What is an async stream?
- What is a switch expression?
- What does `init` do?
- What is a default interface method?
- Why are records a poor fit for EF Core entities?
- Does `string name` guarantee the value is not null?

### [C# 11 and later](../19-versions/csharp-11-and-later.md)

- What does `required` do?
- What is a primary constructor?
- Which newer feature would help your team most?
- What is a list pattern?
- What is a partial property?
- How are a union and a closed class different?
- What are static abstract members used for?
- Can you use these features on .NET Framework 4.8?

### [ASP.NET history](../19-versions/aspdotnet-history.md)

- What is the difference between ASP.NET and ASP.NET Core?
- Why did Microsoft create MVC when Web Forms existed?
- When did Web API and MVC become one?
- What is OWIN, and why did it matter?
- What happened to `HttpContext.Current`?
- Where did `web.config` settings go?
- What is Blazor, and where does it fit?
- Can ASP.NET Core run on .NET Framework?

### [Entity Framework history](../19-versions/entity-framework-history.md)

- What are the main differences between EF 6 and EF Core?
- Why did a query that worked in EF Core 2 fail in EF Core 3?
- Is EF 6 dead?
- What is the difference between Database First, Model First and Code First?
- Why does an entity's navigation property come back empty after a move to EF Core?
- What are complex types?
- How would you move from EF6 to EF Core?
- Why check the SQL after an EF Core upgrade?

### [AngularJS to Angular 2: why the rewrite](../19-versions/angularjs-to-angular-2-why-the-rewrite.md)

- Why did Angular not stay compatible with AngularJS?
- What is the difference between AngularJS and Angular?
- How would you plan a migration from AngularJS?
- What is the digest cycle, and why is it slow on big pages?
- What is a component in AngularJS 1.5, and why did it help migration?
- What does `ngUpgrade` let you do?
- Why did Angular choose TypeScript?
- Your client wants to keep AngularJS for two more years. What do you say?

### [Angular 2 to 14](../19-versions/angular-2-to-14.md)

- What is Ivy?
- How do you upgrade an old Angular app?
- What did typed forms give you?
- What did `providedIn: 'root'` change?
- What did AOT change for you?
- What is lazy loading, and how do you check it works?
- What did version 14 add that changed daily code?
- You inherit an Angular 8 app. What is your first week?

### [Angular 15](../19-versions/angular-15.md)

- What was the main change in Angular 15?
- Why use functional guards?
- What is the directive composition API?
- How do you lazy load a standalone component?
- How is a functional interceptor registered?
- What did `NgOptimizedImage` add?
- Do you still need `NgModule` anywhere after 15?

### [Angular 16](../19-versions/angular-16.md)

- What are signals, and why did Angular add them?
- What is hydration?
- How do you stop memory leaks from subscriptions now?
- What is `computed`, and when does it run?
- What does `withComponentInputBinding` save you?
- Why did the removal of `ngcc` matter?
- What can break SSR when you turn hydration on?
- Should a team on 16 move now?

### [Angular 17](../19-versions/angular-17.md)

- Why is the new control flow better than `*ngFor`?
- What does `@defer` do?
- What changed in the build?
- What should you track in `@for`?
- When would `@defer` not help?
- What changed for the deployment pipeline?
- Can old and new control flow live together?

### [Angular 18](../19-versions/angular-18.md)

- What is zoneless change detection?
- Why prefer `provideHttpClient` to `HttpClientModule`?
- What is event replay?
- What does `@let` solve?
- How would you test a component for zoneless readiness?
- Why did the team move away from Zone.js?
- Should new code still use `HttpClientModule`?
- What is fallback content in `ng-content`?

### [Angular 19](../19-versions/angular-19.md)

- What does "standalone by default" mean for an old project?
- When would you use `linkedSignal`?
- What are signal inputs?
- What is `model()`?
- What is incremental hydration?
- What is render mode per route?
- Would you use `resource` for saving data?
- What is a safe migration path to signal inputs?

### [Angular 20](../19-versions/angular-20.md)

- Are `*ngIf` and `*ngFor` still usable?
- What is `toSignal`?
- Is zoneless ready for production?
- When should you use `effect`?
- Why are `*ngIf` and `*ngFor` deprecated?
- What changed about file names?
- What replaces `@angular/animations` for simple effects?
- How would you move a team from Angular 20 to 22?

### [Angular 21](../19-versions/angular-21.md)

- What changes for an existing app when you upgrade to 21?
- Would you use Signal Forms in production on version 21?
- Why did the team pick Vitest?
- What is Angular Aria?
- How would you check that a zoneless app updates the screen?
- What happens to tests that use `fakeAsync`?
- Why keep reactive forms for now?
- What should you say about AI tooling in the CLI?

### [Angular 22](../19-versions/angular-22.md)

- What does the `OnPush` default change?
- What should you check before upgrading to 22?
- When would you use `httpResource` instead of `HttpClient`?
- A screen stopped updating after the upgrade to 22. Where do you look?
- What can the template `?.` change break?
- How do you handle upload progress in 22?
- What would you tell a manager about upgrading to 22?
- What is `injectAsync` for?

### [TypeScript and RxJS versions that matter](../19-versions/typescript-and-rxjs-versions-that-matter.md)

- What replaced `toPromise()`?
- What is the difference between `any` and `unknown`?
- Why can you not just install the newest TypeScript in an Angular app?
- What does `satisfies` do?
- What do TypeScript types not do?
- What changed in TypeScript 6.0 that could break a build?
- Which RxJS mistake do you see most?
- Do signals replace RxJS in your app?

### [SQL Server versions](../19-versions/sql-server-versions.md)

- Which SQL Server version do you use, and what did it give you?
- What is the compatibility level?
- What is new in SQL Server 2025?
- Your server is SQL Server 2016. What do you tell the manager?
- What is Parameter Sensitive Plan optimisation?
- What is Intelligent Query Processing?
- How is Azure SQL Database different from SQL Server on a virtual machine?
- What is a temporal table used for?
