# Interface segregation principle

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

Your project has an `IUserService` interface with 25 methods. It has login, profile, reports, export and delete. The report page needs only one of them.

You want to unit test the report page. Your fake class must have all 25 methods, so 24 of them throw `NotImplementedException`. Then someone adds method number 26 for login. Your fake does not compile any more, and you never used login.

The interface segregation principle says: make small interfaces, so nobody pays for methods they do not use.

## The idea in plain words

Think of a thali and an à la carte menu. With the thali, you must take every item, even if you only want dal and rice. With à la carte, you order only what you need.

- The big interface is the thali.
- Small interfaces are the separate dishes.
- The class that uses the interface is the customer. It is also called the **client**.

**Interface segregation principle (ISP):** a client should not be forced to depend on methods it does not use.

"Segregation" means keeping things separate. It is the "I" in SOLID. An interface with too many methods is called a **fat interface**.

## How it works

1. **List the clients.** Who uses this interface? The login page, the report page, the admin page.
2. **Mark which methods each client calls.** You will see groups.
3. **Make one small interface per group.** Name it by what the client needs, like `IUserReader`.
4. **Let one class implement many of them.** You do not have to split the class at once.
5. **Change each client to ask for the small interface.**

```mermaid
flowchart LR
    L[Login page] --> A[IUserAuthenticator]
    R[Report page] --> B[IUserReader]
    D[Admin page] --> C[IUserAdmin]
    A --> S[UserService class]
    B --> S
    C --> S
```

Each page now sees only its own part. A change for the admin page does not touch the report page.

## Code you would write at work

Before: every class must fill in everything.

```csharp
public interface IUserRepository
{
    User GetById(int id);
    IReadOnlyList<User> Search(string text);
    void Add(User user);
    void Delete(int id);
    byte[] ExportToExcel();
}

public class ReadOnlyLdapUserRepository : IUserRepository
{
    public User GetById(int id) { /* read from LDAP */ return new User(); }
    public IReadOnlyList<User> Search(string text) { return new List<User>(); }
    // The company directory is read-only, so these are lies:
    public void Add(User user) => throw new NotSupportedException();
    public void Delete(int id) => throw new NotSupportedException();
    public byte[] ExportToExcel() => throw new NotSupportedException();
}
```

After: small interfaces. One class can still implement several.

```csharp
public interface IUserReader
{
    User GetById(int id);
    IReadOnlyList<User> Search(string text);
}

public interface IUserWriter
{
    void Add(User user);
    void Delete(int id);
}

public class SqlUserRepository : IUserReader, IUserWriter
{
    public User GetById(int id) { /* SELECT */ return new User(); }
    public IReadOnlyList<User> Search(string text) { return new List<User>(); }
    public void Add(User user) { /* INSERT */ }
    public void Delete(int id) { /* DELETE */ }
}

public class ReportService
{
    private readonly IUserReader _users;
    public ReportService(IUserReader users) => _users = users; // it can never delete a user
}
```

In ASP.NET Core, both interfaces should share one object in a request. Register the class once and point both interfaces to it:

```csharp
builder.Services.AddScoped<SqlUserRepository>();
builder.Services.AddScoped<IUserReader>(sp => sp.GetRequiredService<SqlUserRepository>());
builder.Services.AddScoped<IUserWriter>(sp => sp.GetRequiredService<SqlUserRepository>());
// Two plain AddScoped<IUserX, SqlUserRepository>() lines would create two objects.
```

Angular follows the same rule with lifecycle hooks. A component implements only the hooks it needs:

```typescript
@Component({ selector: 'app-timer', template: '{{ seconds }}' })
export class TimerComponent implements OnInit, OnDestroy { // not one big "ILifecycle"
  seconds = 0;
  private id?: ReturnType<typeof setInterval>;

  ngOnInit() { this.id = setInterval(() => this.seconds++, 1000); }
  ngOnDestroy() { clearInterval(this.id); } // stop the timer when the component goes away
}
```

This small timer relies on zone.js to refresh the screen. In a zoneless app, make `seconds` a signal.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `MembershipProvider` in ASP.NET is a well-known fat base class. You must override many members, even if you use two. | "Custom membership providers were full of `NotImplementedException`." |
| .NET Framework 4.x: WCF | One large service contract forces every client to take all operations. | "We split WCF contracts by client, so one change did not affect all." |
| .NET Framework 4.5 and later | `IReadOnlyList<T>` and `IReadOnlyCollection<T>` give a small, read-only view of a list. | "I return `IReadOnlyList<T>` when callers should not add items." |
| ASP.NET Core Identity | The store is split into small interfaces such as `IUserStore`, `IUserPasswordStore` and `IUserEmailStore`. | "Identity fixed the old membership problem with small interfaces." |
| C# 8 and .NET Core 3.0 and later | An interface can have a method with a body. This is a **default interface method**. .NET Framework does not support it. | "It helps add a method without breaking old classes. It does not replace splitting." |
| Angular 2 to 22 | One interface per lifecycle hook: `OnInit`, `OnDestroy`, `OnChanges`. | "I implement only the hooks I need." |

## Interview questions

### Q1. What is the interface segregation principle?

**Say this first:** A class should not depend on methods it does not use. So I make small interfaces for each kind of user, instead of one big interface for everyone.

<details>
<summary>Deeper answer</summary>

A fat interface causes three problems:

- Classes write empty methods or throw `NotImplementedException`.
- Fakes in unit tests become long.
- A change for one client forces all other clients to recompile and test again.

Small interfaces also show intent. A constructor with `IUserReader` tells you that the class only reads.

</details>

**Follow-ups:**
- Can one class implement many small interfaces? (Yes, this is normal.)
- How small should an interface be?

**Avoid saying:** "Every interface must have only one method." The size depends on what one client needs.

### Q2. What is the difference between this and single responsibility?

**Say this first:** Single responsibility is about the class that does the work. Interface segregation is about what the caller sees. One class can pass one rule and fail the other.

<details>
<summary>Deeper answer</summary>

A `SqlUserRepository` has one job: user data. So it follows SRP. If it shows one interface with 20 methods, a report page still depends on `Delete`. That fails ISP. You fix it by adding small interfaces, and the class itself can stay as it is.

</details>

**Follow-ups:**
- Can you break ISP without breaking SRP?
- Which one do you fix first?

**Avoid saying:** "They are the same rule for classes and interfaces." The point of view is different.

### Q3. How do you split a fat interface in a live project?

**Say this first:** I do it in small steps. First I create the small interfaces. Then the old interface inherits from them, so nothing breaks. After that I move the clients one by one.

<details>
<summary>Deeper answer</summary>

```csharp
public interface IUserReader { User GetById(int id); }
public interface IUserWriter { void Delete(int id); }

// Old code keeps working during the move. Delete this when nobody uses it.
public interface IUserRepository : IUserReader, IUserWriter { }
```

Steps:

1. Add the small interfaces and let the old one inherit them.
2. Register the small interfaces in the container.
3. Change one client at a time to the small interface.
4. Remove the old interface when it has no users.

Each step is a small pull request that you can release.

</details>

**Follow-ups:**
- How do you find all users of an interface?
- What if other teams use it from a NuGet package?

**Avoid saying:** "I would rewrite it in one go." That is risky in a large live system.

### Q4. Is a generic repository against this principle?

**Say this first:** It can be. A generic `IRepository<T>` gives every entity `Add`, `Update` and `Delete`. But some tables, like an audit log, must never be updated or deleted.

<details>
<summary>Deeper answer</summary>

One fix is to split it into `IReadRepository<T>` and `IWriteRepository<T>`. The audit log then uses only the read part and an `IAuditWriter` with one `Add` method.

Another fix is to write a specific interface for each area, such as `IOrderRepository`, with only the methods that are used.

</details>

**Follow-ups:**
- Do you need a repository on top of EF Core?
- How does this idea link to CQRS? (It also separates reads from writes.)

**Avoid saying:** "A generic repository is always the best practice."

### Q5. Where do you see this principle in .NET?

**Say this first:** The collection interfaces are a good example. `IEnumerable<T>` only loops. `IReadOnlyCollection<T>` adds a count. `ICollection<T>` adds `Add` and `Remove`. I ask for the smallest one I need.

<details>
<summary>Deeper answer</summary>

Other examples:

- `IDisposable` has one method. `IComparable<T>` has one method.
- ASP.NET Core has separate filter interfaces: `IActionFilter`, `IExceptionFilter`, `IAuthorizationFilter`.
- ASP.NET Core Identity has many small store interfaces.

A method that only loops should take `IEnumerable<T>`. Then callers can pass a list, an array or a query.

</details>

**Follow-ups:**
- What do you return from a repository: `IEnumerable`, `IReadOnlyList` or `IQueryable`?
- What does `ICollection<T>` add?

**Avoid saying:** "I always use `List<T>` for parameters." This forces callers to build a list.

### Q6. Do default interface methods in C# 8 solve this problem?

**Say this first:** No. They solve a different problem. They let me add a method to an interface without breaking the classes that already implement it. The interface can still be too big.

<details>
<summary>Deeper answer</summary>

A default interface method has a body in the interface. Old classes compile without changes. But a client still sees all the methods. Also, the feature needs .NET Core 3.0 or later. It does not work on .NET Framework.

There is one more catch. You can call the default method only through the interface type, not through the class type.

</details>

**Follow-ups:**
- When would a library author use them?
- How do they differ from an abstract class?

**Avoid saying:** "Now interfaces can be as big as we want."

### Q7. Can you split interfaces too much?

**Say this first:** Yes. If every method has its own interface, the constructor gets long and the code is hard to read. I group methods that the same client uses together.

<details>
<summary>Deeper answer</summary>

A simple test: if every client that takes `IA` also takes `IB`, join them. If one client uses only half of an interface, split it. Start with one interface and split when a real client needs less.

</details>

**Follow-ups:**
- How do you name small interfaces?
- Do you need an interface for every class?

**Avoid saying:** "Smaller is always better."

## Mistakes in real projects

1. **One interface copied from the class.** The tool "Extract interface" takes all public methods. Fix: pick only the methods that one client needs.
2. **`NotImplementedException` in half of the methods.** Fix: split the interface.
3. **Splitting the interface but injecting the big one.** Fix: change the constructors too, or you gain nothing.
4. **Two registrations create two objects.** The reader and the writer do not share the same state. Fix: register the class once and forward both interfaces to it.
5. **A large shared TypeScript model.** A component takes a full `User` with 40 fields to show a name. Fix: use `Pick<User, 'id' | 'name'>` or a small interface.

## Compare with

| | Interface segregation | Liskov substitution |
| --- | --- | --- |
| Protects | The caller from methods it does not need | The caller from a child that behaves badly |
| Sign of a problem | Fat interface, long fakes | Override that throws or does nothing |
| Fix | Split the interface | Change the class design |
| How they meet | A fat interface forces fake methods | Those fake methods break the promise |

See also [Liskov substitution principle](liskov-substitution-principle.md) and [single responsibility principle](single-responsibility-principle.md).

## Where I used this

- Which interface in your project has the most methods? Who uses which part?
- Did a unit test ever need a very long fake or a lot of mock setup?
- Did you split a WCF contract, a repository or a large service interface?
- How did you make the split safe for other teams?

## Remember this

- ISP: do not force a client to depend on methods it does not use.
- One class can implement many small interfaces.
- SRP looks at the class. ISP looks at what the caller sees.
- Sign: `NotImplementedException` and long fakes in tests.
- Split by client need, not one method per interface.
