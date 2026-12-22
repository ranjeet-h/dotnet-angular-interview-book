# Factory, Abstract Factory and Builder

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A user picks PDF, Excel or CSV on the report page. The code that creates the right exporter is a `switch`. The same `switch` is copied in the web app, the email job and the API. You add a Word export and forget one copy.

In another place, a class has a constructor with nine parameters. You read `new Report("Sales", null, true, false, null, 10, ...)`. Nobody knows what the third value means.

These are both problems with creating objects. Factory solves the first one. Builder solves the second one.

## The idea in plain words

Think of buying food.

- **Factory:** at a dosa counter you say "masala dosa". The cook decides how to make it. You ask by name, and you get the item.
- **Abstract Factory:** you choose a South Indian or a Punjabi thali. Every item in the thali matches. You never get a mix by mistake.
- **Builder:** at a sandwich counter you choose step by step: bread, filling, sauce. At the end you say "done", and you get the sandwich.

The one-line meanings:

- A **factory** hides which class is created.
- An **abstract factory** creates a family of objects that belong together.
- A **builder** creates one complex object step by step.

All three are creational patterns. This means they are about creating objects.

## How it works

People use the word "factory" for three different things. Interviewers check if you know them.

| Name | What it is | In the GoF book? |
| --- | --- | --- |
| **Simple factory** | One class with a `switch` that returns the right object | No |
| **Factory Method** | A base class has a virtual or abstract method that creates the object. Child classes decide which one | Yes |
| **Abstract Factory** | An interface with several create methods, for a matching family | Yes |

How a factory works at run time:

1. The caller has a value, such as `"pdf"`.
2. The caller asks the factory for an exporter.
3. The factory picks the class and creates it, or gets it from the DI container.
4. The caller uses only the interface.

```mermaid
flowchart LR
    C[ReportController] -->|"Create(pdf)"| F[ExporterFactory]
    F --> P[PdfExporter]
    F --> X[ExcelExporter]
    P -.implements.-> I[IReportExporter]
    X -.implements.-> I
    C -->|uses only| I
```

How a builder works:

1. You create the builder.
2. You call small methods with clear names. Each one returns the builder, so you can chain calls. This style is a **fluent interface**.
3. You call `Build()`. It checks the values and returns the finished object.

## Code you would write at work

**Simple factory** with DI, in ASP.NET Core. The factory does not use `new`, so exporters can have their own dependencies.

```csharp
public interface IReportExporter
{
    string Format { get; }            // "pdf", "excel"
    byte[] Export(Report report);
}

public class ReportExporterFactory
{
    private readonly Dictionary<string, IReportExporter> _exporters;

    // The container passes all registered exporters.
    public ReportExporterFactory(IEnumerable<IReportExporter> exporters) =>
        _exporters = exporters.ToDictionary(e => e.Format, StringComparer.OrdinalIgnoreCase);

    public IReportExporter Create(string format) =>
        _exporters.TryGetValue(format, out var exporter)
            ? exporter
            : throw new NotSupportedException("Format not supported: " + format);
}

// Program.cs
builder.Services.AddScoped<IReportExporter, PdfExporter>();
builder.Services.AddScoped<IReportExporter, ExcelExporter>();
builder.Services.AddScoped<ReportExporterFactory>();
```

**Factory Method:** the base class fixes the steps, and the child creates the object.

```csharp
public abstract class ImportJob
{
    protected abstract IFileParser CreateParser(); // the factory method

    public void Run(string path)
    {
        var parser = CreateParser();               // the base class does not know the type
        foreach (var row in parser.Parse(path)) { /* save the row */ }
    }
}

public class CsvImportJob : ImportJob
{
    protected override IFileParser CreateParser() => new CsvParser();
}
```

**Abstract Factory:** a family that must match.

```csharp
public interface ICloudFactory
{
    IFileStorage CreateStorage();
    IMessageQueue CreateQueue();
}

public class AzureCloudFactory : ICloudFactory   // everything is Azure
{
    public IFileStorage CreateStorage() => new AzureBlobStorage();
    public IMessageQueue CreateQueue() => new AzureServiceBusQueue();
}

public class LocalCloudFactory : ICloudFactory   // everything runs on the developer's PC
{
    public IFileStorage CreateStorage() => new DiskStorage();
    public IMessageQueue CreateQueue() => new InMemoryQueue();
}
```

**Builder:** clear names, and one place to check the rules.

```csharp
public class EmailBuilder
{
    private readonly List<string> _to = new List<string>();
    private string _subject = "";
    private string _body = "";

    public EmailBuilder To(string address)   { _to.Add(address); return this; }
    public EmailBuilder Subject(string text) { _subject = text;  return this; }
    public EmailBuilder Body(string html)    { _body = html;     return this; }

    public Email Build()
    {
        if (_to.Count == 0) throw new InvalidOperationException("Add at least one receiver.");
        return new Email(_to.ToArray(), _subject, _body); // Email itself has no setters
    }
}

// Use:
var email = new EmailBuilder().To("a@b.com").Subject("Invoice").Body("<p>Hi</p>").Build();
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `DbProviderFactories.GetFactory("System.Data.SqlClient")` returns a `DbProviderFactory`. MVC 5 has `IControllerFactory`. | "ADO.NET is the classic abstract factory. It creates a matching connection, command and parameter." |
| ASP.NET Core 1.0 to 7 | `ILoggerFactory`, `IHttpClientFactory` (from 2.1), `IServiceScopeFactory`. Teams pick one from `IEnumerable<T>`. | "I inject all implementations, and a small factory picks one by key." |
| .NET 8 and later | **Keyed services**: `AddKeyedScoped<IReportExporter, PdfExporter>("pdf")`. Get one with `GetRequiredKeyedService`. | "Keyed services replace many small factories." |
| C# 9 and later | Records with `init` and `with`, and target-typed `new()`. | "For a simple object I use an object initializer, not a builder." |
| C# 11 and later | `required` properties. The compiler checks that the caller sets them. | "`required` removes one reason to write a builder." |
| Angular 2 to 22 | `useFactory` in a provider creates a service. `FormBuilder` builds reactive forms. | "`useFactory` is a factory, and `FormBuilder` makes form code shorter." |

## Interview questions

### Q1. What is the factory pattern, and why do we use it?

**Say this first:** A factory is one place that creates objects. The caller asks for what it needs and gets an interface back. It does not know which class was created. So when I add a new type, the callers do not change.

<details>
<summary>Deeper answer</summary>

Use it when:

- The type depends on a run-time value, such as user input or a setting.
- Creating the object takes several steps.
- The same creation code is in many places.

If the type is known at startup, you do not need a factory. Register it in the DI container and inject it.

</details>

**Follow-ups:**
- What is the difference between a simple factory and Factory Method?
- How do you avoid the `switch` in the factory?

**Avoid saying:** "A factory is used to avoid the `new` keyword." The goal is to hide the choice of class.

### Q2. What is the difference between Factory Method and Abstract Factory?

**Say this first:** Factory Method creates one product, and a child class decides which one. Abstract Factory creates a family of related products that must match.

<details>
<summary>Deeper answer</summary>

| | Factory Method | Abstract Factory |
| --- | --- | --- |
| Creates | One product | A family of products |
| Shape | One method in a base class | An interface with many create methods |
| How you extend it | A new child class | A new factory class for a new family |
| Example | `CsvImportJob.CreateParser()` | `DbProviderFactory` |

It is easy to add a new family to an abstract factory. It is hard to add a new product, because every factory class must change.

</details>

**Follow-ups:**
- Can an abstract factory use factory methods inside? (Yes, it often does.)
- Which one did you use in your project?

**Avoid saying:** "Abstract Factory is a factory with an abstract class." The key word is "family".

### Q3. Give a real example of Abstract Factory in .NET.

**Say this first:** `DbProviderFactory` in ADO.NET. It creates a connection, a command and a parameter that work together. The SQL Server factory gives SQL Server objects, and the Oracle factory gives Oracle objects.

<details>
<summary>Deeper answer</summary>

```csharp
// .NET Framework 4.x: the provider name comes from web.config
DbProviderFactory factory = DbProviderFactories.GetFactory("System.Data.SqlClient");

using (DbConnection connection = factory.CreateConnection())
using (DbCommand command = factory.CreateCommand())
{
    connection.ConnectionString = connectionString;
    command.Connection = connection;          // both come from the same family
    command.CommandText = "SELECT COUNT(*) FROM Orders";
    connection.Open();
    int count = Convert.ToInt32(command.ExecuteScalar());
}
```

In modern .NET, you first register the provider with `DbProviderFactories.RegisterFactory`. There is no `machine.config` that lists the providers for you.

</details>

**Follow-ups:**
- Why is this class not used much with EF Core?
- What would break if you mix a SQL command with an Oracle connection?

**Avoid saying:** "I have never seen it." You have, if you used ADO.NET providers.

### Q4. What is the builder pattern, and when do you use it?

**Say this first:** A builder creates a complex object step by step. I use it when an object has many optional parts, or when the values must be checked together before the object exists.

<details>
<summary>Deeper answer</summary>

A constructor with many optional parameters is called a **telescoping constructor**. Calls to it are hard to read. A builder gives each value a name and checks the rules in `Build()`.

A very good use is **test data**. `new OrderBuilder().WithLines(3).Paid().Build()` makes a test easy to read.

In C#, first try named arguments, an object initializer, `init` or `required`. They cover most simple cases with no extra class.

</details>

**Follow-ups:**
- What is a fluent interface?
- What is the Director in the GoF builder? (A class that runs the build steps in a fixed order.)

**Avoid saying:** "A builder is for every class with a constructor."

### Q5. What is the difference between Factory and Builder?

**Say this first:** A factory decides which class to create and returns it in one call. A builder creates one object in many steps. Factory is about "which one". Builder is about "how to put it together".

<details>
<summary>Deeper answer</summary>

| | Factory | Builder |
| --- | --- | --- |
| Question | Which type? | Which parts? |
| Calls | One | Many, then `Build()` |
| Result | One of several classes behind an interface | Usually one class with different values |
| .NET example | `IHttpClientFactory.CreateClient("orders")` | `WebApplication.CreateBuilder(args)` ... `Build()` |

You can use both. A factory can use a builder inside.

</details>

**Follow-ups:**
- Is `StringBuilder` a builder pattern?
- Which pattern is `ConfigurationBuilder`?

**Avoid saying:** "They are the same because both create objects."

### Q6. How do you use a factory with dependency injection?

**Say this first:** The factory gets its objects from the container, not from `new`. I inject `IEnumerable<IReportExporter>` and pick by a key. In .NET 8 and later I can use keyed services.

<details>
<summary>Deeper answer</summary>

If the factory writes `new PdfExporter()`, then `PdfExporter` cannot get a logger or a repository from DI.

With keyed services (.NET 8 and later):

```csharp
builder.Services.AddKeyedScoped<IReportExporter, PdfExporter>("pdf");
builder.Services.AddKeyedScoped<IReportExporter, ExcelExporter>("excel");

public class ReportExporterFactory(IServiceProvider services) // primary constructor, C# 12
{
    // Only this factory touches IServiceProvider, so the rest of the code stays clean.
    public IReportExporter Create(string format) =>
        services.GetRequiredKeyedService<IReportExporter>(format);
}
```

`GetRequiredKeyedService` throws an exception for an unknown key. So check user input first, and return 400 for a bad format.

With Autofac in .NET Framework, `Keyed` registrations and `IIndex<K, V>` do the same job.

</details>

**Follow-ups:**
- Is `IServiceProvider` inside a factory a service locator?
- What if creating all exporters is slow?

**Avoid saying:** "With DI we never need factories." You still need one when the choice is made at run time.

### Q7. What is the difference between Factory and Strategy?

**Say this first:** A factory creates an object. A strategy is the object that does the work. They are often used together: the factory picks the strategy, and the caller runs it.

<details>
<summary>Deeper answer</summary>

In the report example, `PdfExporter` and `ExcelExporter` are strategies, because each one exports in its own way. `ReportExporterFactory` picks one of them. Factory is creational. Strategy is behavioural.

</details>

**Follow-ups:**
- Can you use Strategy without a factory? (Yes, the caller can pass the strategy.)
- Where does the `switch` go when you use both?

**Avoid saying:** "Strategy is another name for factory."

### Q8. What is a static factory method?

**Say this first:** It is a static method on a class that creates an object of that class. It has a clear name, and it can check the input first. For example, `TimeSpan.FromMinutes(5)`.

<details>
<summary>Deeper answer</summary>

Good reasons to use one:

- The name explains the meaning: `Money.FromRupees(100)`.
- It can be async. A constructor cannot be async.

```csharp
public class ExchangeRates
{
    private readonly Dictionary<string, decimal> _rates;
    private ExchangeRates(Dictionary<string, decimal> rates) => _rates = rates;

    public static async Task<ExchangeRates> LoadAsync(IRatesApi api)
    {
        var rates = await api.GetRatesAsync(); // not possible in a constructor
        return new ExchangeRates(rates);
    }
}
```

This is not the GoF Factory Method, because there is no child class that decides.

</details>

**Follow-ups:**
- Why can a constructor not be async?
- Name some static factory methods in .NET. (`Task.FromResult`, `Guid.NewGuid`)

**Avoid saying:** "It is the Factory Method pattern." The names are close, but the idea is different.

## Mistakes in real projects

1. **A factory for one class.** It adds a file and hides nothing. Fix: inject the class directly.
2. **`new` inside the factory for classes that need DI.** Fix: get them from the container.
3. **Returning `null` for an unknown type.** The error shows up far away as a `NullReferenceException`. Fix: throw a clear exception, or return a "not supported" result.
4. **The factory creates a disposable object, and nobody disposes it.** Fix: decide who owns the object. The caller must use `using`, or the container must own it.
5. **One builder reused for two objects.** Values from the first object stay in the second. Fix: create a new builder each time.

## Compare with

| | Simple factory | Factory Method | Abstract Factory | Builder |
| --- | --- | --- | --- | --- |
| Main question | Which class for this value? | Which class does this child need? | Which matching family? | Which parts and values? |
| Shape | One class, one method | Overridable method in a base class | Interface with many create methods | Chained methods, then `Build()` |
| Easy to add | A new type | A new child class | A new family | A new optional part |
| .NET example | Your own exporter factory | `CreateParser()` in a base job | `DbProviderFactory` | `WebApplicationBuilder` |

See also [design patterns overview](design-patterns-overview.md) and [open-closed principle](open-closed-principle.md).

## Where I used this

- Where does your app choose a class from user input or a setting? Is the choice in one place?
- Which object in your project has a long constructor? Would a builder or named arguments help?
- Did you use `DbProviderFactory`, `IHttpClientFactory` or an MVC controller factory?
- Do you use builders for test data? How did tests change?

## Remember this

- Factory: which class? Builder: which parts?
- Factory Method makes one product. Abstract Factory makes a matching family.
- A simple factory is common, but it is not in the GoF book.
- With DI, the factory asks the container. .NET 8 and later has keyed services.
- Try `required`, `init` and named arguments before you write a builder.
