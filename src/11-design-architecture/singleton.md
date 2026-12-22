# Singleton

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your app reads 200 settings from a slow file. Each class that needs a setting creates `new AppSettingsReader()`. So the app reads the same file hundreds of times a minute.

You want to read it once and share the result. You need one object, and every class should use that same object.

The singleton pattern gives you this. Interviewers love it because it looks easy, but the thread-safe version has traps.

## The idea in plain words

Think of the station master's clock at a railway station. There is one official clock. Every announcement and every train uses it. If each platform had its own clock, trains would leave at different times.

- The official clock is the one object.
- The station is your running app.
- Another station has its own clock. In the same way, another server has its own singleton.

**Singleton** is a pattern that makes sure a class has only one object, and gives one place to get it.

It is a creational pattern, because it is about creating objects.

## How it works

A singleton class has three parts:

1. **A private constructor.** No other class can write `new`.
2. **A static field** that holds the one object. Static means it belongs to the class, not to an object.
3. **A public static property**, usually called `Instance`, that returns it.

The hard part is **thread safety**. A web app runs many requests at the same time, on many threads. Two threads can both see "no object yet" and create two objects.

```mermaid
sequenceDiagram
    participant A as Thread A
    participant S as Singleton class
    participant B as Thread B
    A->>S: Is the object null? Yes
    B->>S: Is the object null? Yes
    A->>S: Create object 1
    B->>S: Create object 2 (the bug)
```

.NET gives you two easy ways to fix this:

- A **static field initializer**. The runtime runs it only once, even with many threads.
- **`Lazy<T>`**. It creates the object on first use, once, and it is thread-safe by default.

In a modern app you often need neither. You register a normal class as a singleton in the DI container.

## Code you would write at work

The best hand-written version, with `Lazy<T>` (.NET Framework 4.0 and later):

```csharp
public sealed class AppSettingsCache // sealed: nobody can inherit and make a second one
{
    private static readonly Lazy<AppSettingsCache> _instance =
        new Lazy<AppSettingsCache>(() => new AppSettingsCache()); // runs once, on first use

    public static AppSettingsCache Instance => _instance.Value;

    private readonly Dictionary<string, string> _settings;

    private AppSettingsCache() // private: no "new" from outside
    {
        _settings = new Dictionary<string, string> { ["Currency"] = "INR" }; // read the file here
    }

    // Safe for many threads, because nobody changes the dictionary after creation.
    public string Get(string key) => _settings[key];
}

// Use: var currency = AppSettingsCache.Instance.Get("Currency");
```

The shortest version. It is thread-safe too:

```csharp
public sealed class Clock
{
    public static readonly Clock Instance = new Clock(); // the runtime runs this once
    static Clock() { }  // delays creation until the first use of the class
    private Clock() { }
}
```

The version interviewers ask you to write by hand is **double-checked locking**:

```csharp
public sealed class ReportCache
{
    private static volatile ReportCache _instance; // volatile: other threads see a finished object
    private static readonly object _lock = new object();
    private ReportCache() { }

    public static ReportCache Instance
    {
        get
        {
            if (_instance == null)          // check 1: skip the slow lock most of the time
            {
                lock (_lock)
                {
                    if (_instance == null)  // check 2: another thread may have created it
                        _instance = new ReportCache();
                }
            }
            return _instance;
        }
    }
}
```

What you should do in ASP.NET Core. The class is normal, and the container keeps one object:

```csharp
builder.Services.AddSingleton<ICurrencyRates, CachedCurrencyRates>();
// In a test you can still write: new CachedCurrencyRates(...)
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 3.5 | No `Lazy<T>`. Teams use a static field or double-checked locking. | "In old code I often see double-checked locking with `volatile`." |
| .NET Framework 4.0 and later | `Lazy<T>` is available. One singleton lives in each **app domain**. IIS makes a new app domain when it recycles the app. | "The singleton is lost when the app pool recycles." |
| ASP.NET Core 1.0 to 10 and later | `AddSingleton` in the built-in container. One object per container, which means per running app. | "I let the container manage it, so I can test and dispose it." |
| .NET 9 and later (C# 13) | A new type, `System.Threading.Lock`, can be used with the `lock` keyword. | "The idea is the same. The lock object has its own type now." |
| AngularJS (1.x) | Every service and factory is a singleton for the app. | "AngularJS services are singletons by default." |
| Angular 6 to 22 | `@Injectable({ providedIn: 'root' })` gives one object for the app. A service in a component's `providers` gets one object per component. | "Root services are singletons. Component providers are not." |

## Interview questions

### Q1. What is the singleton pattern?

**Say this first:** It makes sure that a class has only one object in the app, and gives one place to get it. The class has a private constructor and a static property that returns the object.

<details>
<summary>Deeper answer</summary>

Good uses are things that are shared and safe to share: a settings cache, a logger, a connection to Redis. It is a bad choice for data that belongs to one user or one request.

"One object" means one per process. If you run three servers, you have three objects.

</details>

**Follow-ups:**
- Why is the constructor private?
- Why do we mark the class `sealed`?

**Avoid saying:** "One object for all servers." Each process has its own.

### Q2. How do you make a singleton thread-safe?

**Say this first:** I use `Lazy<T>`. It creates the object on first use and handles the locking for me. A static readonly field is also safe. In ASP.NET Core I use `AddSingleton`.

<details>
<summary>Deeper answer</summary>

| Way | Thread-safe | Created when |
| --- | --- | --- |
| `if (_x == null) _x = new X()` | No | First use |
| `lock` on every read | Yes, but slower | First use |
| Double-checked locking | Yes, with `volatile` | First use |
| Static readonly field | Yes | Before first use of the class |
| `Lazy<T>` | Yes, by default | First use of `Value` |

These ways make only the **creation** safe. If the object holds a normal `Dictionary` that many threads change, it can still break. Use `ConcurrentDictionary`, a lock, or data that never changes.

</details>

**Follow-ups:**
- Is the object itself thread-safe after creation?
- What happens if the constructor throws inside `Lazy<T>`?

**Avoid saying:** "`Lazy<T>` makes my class thread-safe." It protects only the creation.

### Q3. Why do we check for null two times in double-checked locking?

**Say this first:** The first check avoids the lock when the object already exists. The second check is inside the lock. It stops a waiting thread from creating a second object.

<details>
<summary>Deeper answer</summary>

Trace two threads:

1. Threads A and B both see `null` in check 1.
2. A takes the lock. B waits.
3. A sees `null` in check 2, creates the object, and leaves the lock.
4. B takes the lock. Check 2 now finds an object, so B does not create one.

Without check 2, B would create a second object.

The `volatile` keyword stops other threads from seeing the reference before the object is fully built.

</details>

**Follow-ups:**
- What does `volatile` do?
- Why not lock on `this` or on a string?

**Avoid saying:** "The second check is only for extra safety." Without it, the code is wrong.

### Q4. What is the difference between a singleton and a static class?

**Say this first:** A singleton is a real object. It can implement an interface, be passed as a parameter and be replaced in tests. A static class has no object, so it can do none of these.

<details>
<summary>Deeper answer</summary>

| | Singleton | Static class |
| --- | --- | --- |
| Is there an object? | Yes, one | No |
| Implements an interface | Yes | No |
| Can be injected or mocked | Yes, through an interface | No |
| Inherits from a class | Yes | No |
| Good for | Shared state, such as a cache | Pure helper methods, such as `Math.Max` |

Use a static class when there is no state and no outside call. Use a DI singleton when there is state or when tests need a fake.

</details>

**Follow-ups:**
- Can a static class have a constructor? (Yes, a static one with no parameters.)
- When did you choose a static class?

**Avoid saying:** "Static classes are faster, so they are better." The difference is too small to matter.

### Q5. Is singleton an anti-pattern?

**Say this first:** The hand-written version with `Instance` often is. It hides the dependency and makes tests hard. One shared object is fine when the DI container manages it.

<details>
<summary>Deeper answer</summary>

Problems with `Settings.Instance` inside your code:

- The constructor does not show that the class needs settings.
- A test cannot replace it with a fake.
- State stays between tests, so the order of tests can change the result.
- The class does two jobs: its own work, and control of its own lifetime.

With `AddSingleton<ISettings, Settings>()`, the class is normal and the constructor shows the need.

</details>

**Follow-ups:**
- How do you test old code that uses `X.Instance`?
- How do you remove a singleton from old code step by step?

**Avoid saying:** "Singleton is always bad." Loggers, caches and `ConnectionMultiplexer` are good singletons.

### Q6. How can a singleton be broken?

**Say this first:** Reflection can call the private constructor. A binary or JSON tool can create a new object when it reads data back. Cloning can also make a copy. In .NET Framework, a second app domain has its own object.

<details>
<summary>Deeper answer</summary>

```csharp
// Reflection ignores "private".
var second = (AppSettingsCache)Activator.CreateInstance(typeof(AppSettingsCache), nonPublic: true);
Console.WriteLine(ReferenceEquals(second, AppSettingsCache.Instance)); // False
```

Ways to protect it:

- Throw an exception in the constructor if the object already exists.
- Do not implement `ICloneable`, and do not serialize the singleton.
- Mark the class `sealed`, so a nested child class cannot make another one.

In daily work this is rare. It is mostly an interview question.

</details>

**Follow-ups:**
- What is reflection?
- Does an app pool recycle break it? (It creates a new one, and the old state is lost.)

**Avoid saying:** "It is not possible, the constructor is private."

### Q7. Is a singleton shared between servers?

**Say this first:** No. Each server, and each process on it, has its own object. If I run three instances in Azure App Service, I have three caches. For shared data I use Redis or the database.

<details>
<summary>Deeper answer</summary>

This causes a real bug. A user updates a price. Server 1 clears its own cache. Servers 2 and 3 still show the old price.

Fixes:

- Put the shared data in a **distributed cache**, such as Redis.
- Use a short expiry time on each server's cache.
- Send a message to all servers to clear the cache.

A singleton is also not a lock for a scheduled job. With three servers, the job runs three times. Use a database lock, or a tool like Hangfire with shared storage.

</details>

**Follow-ups:**
- What is a web garden in IIS? (One app pool with more than one worker process.)
- How do you run a job on only one server?

**Avoid saying:** "Yes, it is one for the whole application." It is one per process.

### Q8. Can you use DbContext or HttpClient as a singleton?

**Say this first:** `DbContext`: no, because it is not thread-safe and it keeps growing. `HttpClient`: sharing one is fine, and creating one per call is the real mistake. In ASP.NET Core I use `IHttpClientFactory`.

<details>
<summary>Deeper answer</summary>

- **`DbContext`** tracks every entity it loads. One shared object breaks when two requests use it together. Register it as scoped.
- **`HttpClient`** is thread-safe for sending requests. Creating and disposing one per call leaves closed sockets waiting, and the server can run out of ports. This is **socket exhaustion**.
- A long-lived `HttpClient` can miss a DNS change. `IHttpClientFactory`, or `PooledConnectionLifetime` on `SocketsHttpHandler`, fixes this in modern .NET.

</details>

**Follow-ups:**
- What is a captive dependency?
- Which lifetime does `AddDbContext` use? (Scoped.)

**Avoid saying:** "One `DbContext` for the app saves connections." Connection pooling already does that.

### Q9. How do singletons work in Angular?

**Say this first:** A service with `providedIn: 'root'` has one object for the whole app. If I add the same service to a component's `providers`, each copy of that component gets its own object.

<details>
<summary>Deeper answer</summary>

Lazy loaded parts can also have their own **injector**. An injector is the Angular object that creates and stores services. If a lazy route or lazy module lists the service in its `providers`, that part gets a separate object. This is a common cause of "my cart is empty on this page".

`providedIn: 'root'` also lets the build remove the service when nothing uses it. This is called **tree shaking**.

</details>

**Follow-ups:**
- What was the `forRoot()` pattern for?
- When do you want one service object per component?

**Avoid saying:** "All Angular services are always singletons."

## Mistakes in real projects

1. **User data in a singleton.** `CurrentUser.Instance` shows one user's data to another user. Fix: use a scoped service, or read from `HttpContext.User`.
2. **A normal `Dictionary` changed by many threads.** It can throw errors or lose data. Fix: use `ConcurrentDictionary`, `IMemoryCache` or a lock.
3. **A singleton that takes a scoped service.** The scoped object lives too long. Fix: inject `IServiceScopeFactory` and create a scope.
4. **A cache that only grows.** Memory goes up until the app restarts. Fix: set an expiry time and a size limit.
5. **An error in the constructor.** With a static field, every later use throws `TypeInitializationException` until the app restarts. Fix: keep the constructor small, and load data in a method that you can call again.

## Compare with

| | Hand-written singleton | DI singleton | Scoped service |
| --- | --- | --- | --- |
| Who creates it | The class itself | The container | The container |
| Lives for | The process or app domain | The life of the app | One HTTP request |
| Easy to fake in tests | No | Yes | Yes |
| Disposed at the end | Not by itself | Yes, when the app stops | Yes, when the request ends |

See [dependency injection and service lifetimes](../05-aspnet-core/dependency-injection.md) and [threads, lock and race conditions](../01-csharp/threads-threadpool-lock-race-conditions-and-deadlocks.md).

## Where I used this

- Which class in your .NET Framework project has a static `Instance`? Is it thread-safe?
- What do you keep in a singleton: settings, cache or a client? Why is it safe?
- Did you ever see wrong data because each server had its own cache?
- Did you replace a hand-written singleton with DI? What got easier?

## Remember this

- Private constructor, static field, public `Instance`, `sealed` class.
- By hand: use `Lazy<T>`. In ASP.NET Core: use `AddSingleton`.
- Double-checked locking needs two null checks and `volatile`.
- `Lazy<T>` protects the creation, not the data inside.
- One object per process, not one for all servers.
