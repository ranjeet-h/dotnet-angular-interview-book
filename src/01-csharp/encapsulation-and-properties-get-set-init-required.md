# Encapsulation and properties (get, set, init, required)

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A `BankAccount` class has a public field called `Balance`. Any code in the project can write `account.Balance = -5000`. One day a report shows a negative balance in production. The field is set in 40 places, and nobody knows which one did it.

The fix is to stop outside code from touching the data directly. The class keeps the balance private. Outside code must call a method like `Withdraw`, and that method checks the rules first. This idea is **encapsulation**, and properties are the main C# tool for it.

## The idea in plain words

Think of a bank ATM. The cash sits in a locked vault inside the machine. You cannot open the vault. You put in your card and PIN, and the machine checks your balance before it gives cash.

- The vault is a **private field**.
- The ATM screen and buttons are the **public methods and properties**.
- The balance check is the **validation** inside them.
- The bank can change the vault design without changing how you use the ATM.

**Encapsulation** means a class keeps its data private and lets outside code use it only through public members that protect the rules.

A **property** looks like a field from outside, but it runs code inside. It has a `get` accessor (code that runs when you read it) and a `set` or `init` accessor (code that runs when you write it).

## How it works

1. **Make the data private.** A private field can be used only inside its own class.
2. **Expose a property.** The compiler turns a property into two hidden methods. For a property `Age`, it creates `get_Age()` and `set_Age(int value)`.
3. **Add rules.** Put checks in the `set` accessor. Inside `set`, the word `value` holds what the caller assigned.
4. **Use auto-properties when there are no rules.** `public string Name { get; set; }` is an **auto-implemented property**. The compiler creates a hidden private field for you, called the **backing field**.
5. **Limit who can write.** Choose the right kind of property from the table below.

| Property shape | Who can set it | When | Since |
| --- | --- | --- | --- |
| `{ get; set; }` | any code | any time | C# 3 |
| `{ get; private set; }` | only this class | any time | C# 3 |
| `{ get; }` | only a constructor | while the object is created | C# 6 |
| `{ get; init; }` | any code, in an object initializer | only while the object is created | C# 9 |
| `required ... { get; init; }` | any code, and the caller must set it | only while the object is created | C# 11 |

An **object initializer** is the `{ Name = "Asha" }` part in `new Customer { Name = "Asha" }`.

```mermaid
flowchart LR
    Caller[Outside code] -->|account.Withdraw 500| M[Public method]
    M -->|checks amount and balance| F[(Private field _balance)]
    Caller -.->|account._balance = -5000| X[Not allowed: compile error]
```

## Code you would write at work

A class that protects its own data. This works on .NET Framework 4.6.1 (C# 7.3):

```csharp
public class BankAccount
{
    private decimal _balance; // outside code cannot change this directly

    public string AccountNumber { get; }   // get-only: set once, in the constructor
    public decimal Balance => _balance;    // read-only view of the field

    public BankAccount(string accountNumber, decimal openingBalance)
    {
        if (string.IsNullOrWhiteSpace(accountNumber))
            throw new ArgumentException("Account number is required.", nameof(accountNumber));
        AccountNumber = accountNumber;
        _balance = openingBalance;
    }

    public void Withdraw(decimal amount)
    {
        if (amount <= 0) throw new ArgumentOutOfRangeException(nameof(amount));
        if (amount > _balance) throw new InvalidOperationException("Not enough balance.");
        _balance -= amount; // the only place that lowers the balance
    }
}
```

A full property with a rule in the setter. This shape works in every C# version:

```csharp
private int _age;

public int Age
{
    get { return _age; }
    set
    {
        // "value" is what the caller assigned, for example person.Age = 30
        if (value < 0 || value > 150) throw new ArgumentOutOfRangeException(nameof(value));
        _age = value;
    }
}
```

`init` and `required` for a DTO (a **data transfer object**, a class that only carries data). This needs C# 11, so .NET 7 or later:

```csharp
public class CustomerDto
{
    public required string Name { get; init; } // caller must set it
    public string? City { get; init; }         // optional, but fixed after creation
}

var c = new CustomerDto { Name = "Asha", City = "Pune" };
// c.Name = "Ravi";             // compile error: init-only property
// var d = new CustomerDto();   // compile error: required member Name is not set
```

The `field` keyword gives you a rule without writing the backing field yourself. This needs C# 14, so .NET 10 or later:

```csharp
public string Name
{
    get;
    set => field = value?.Trim() ?? throw new ArgumentNullException(nameof(value)); // "field" is the hidden backing field
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x (C# 7.3 is the default and the highest supported) | Full properties, auto-properties, `private set`. C# 6 added get-only auto-properties, initializers like `= "x"` and `=>` bodies. | "In our 4.6.1 project we used get-only properties set in the constructor, and `private set` when the class itself changes the value." |
| .NET 5 (C# 9) | Added `init` accessors and records. | "`init` lets callers use an object initializer, and then the value cannot change." |
| .NET 7 (C# 11) | Added the `required` modifier and the `[SetsRequiredMembers]` attribute. | "`required` makes the compiler check that the caller set the property." |
| .NET 10 (C# 14) | Added the `field` keyword inside property accessors. | "Now I can add a rule to an auto-property without writing a private field." |

## Interview questions

### Q1. What is encapsulation?

**Say this first:** Encapsulation means a class keeps its data private and exposes it only through public methods and properties. Those members check the rules. So the object can never get into a wrong state from outside.

<details>
<summary>Deeper answer</summary>

It has two parts. First, **data hiding**: fields are `private`. Second, **controlled access**: public members decide what outside code may read or change. In the `BankAccount` example, no caller can set a negative balance. They must call `Withdraw`, and it checks the amount.

The benefit is that the rules live in one place. You can also change the inside, for example store paise as `long` instead of rupees as `decimal`, without breaking callers.

</details>

**Follow-ups:**
- How is encapsulation different from abstraction?
- Is a class with only public getters and setters encapsulated?

**Avoid saying:** "Encapsulation means making all fields private." Private fields with a public setter that has no rules give almost no protection.

### Q2. What is the difference between a field and a property?

**Say this first:** A field is a variable that stores data. A property is a pair of methods, `get` and `set`, that look like a field from outside. A property can check values, compute values and limit who can write.

<details>
<summary>Deeper answer</summary>

Other differences matter in real work:

- You cannot pass a property as a `ref` or `out` argument. A field you can.
- Interfaces can declare properties, but not instance fields.
- Data binding in WPF, WinForms and many serializers works on properties, not fields.
- Changing a public field to a property later is a **breaking change** for compiled callers. The IL (the compiled code) changes from a field access to a method call. So start with a property.

</details>

**Follow-ups:**
- Where is the data stored for an auto-property?
- Can a property have only a getter?

**Avoid saying:** "Properties are slower than fields." The JIT compiler usually inlines simple getters, so the cost is close to zero.

### Q3. What is an auto-implemented property?

**Say this first:** It is a property with no body, like `public string Name { get; set; }`. The compiler creates a hidden private backing field and the get and set code for you. Use it when there are no rules to check.

<details>
<summary>Deeper answer</summary>

Auto-properties came in C# 3. C# 6 added two things that work on .NET Framework 4.6.1:

```csharp
public string Country { get; set; } = "India"; // initializer
public DateTime CreatedOn { get; } = DateTime.UtcNow; // get-only, set once
```

The backing field has a compiler-made name that you cannot type in code. In C# 14 you can reach it with the `field` keyword inside the accessor.

</details>

**Follow-ups:**
- How do you add validation to an auto-property?
- What is the `field` keyword in C# 14?

**Avoid saying:** "Auto-properties are the same as public fields." They are still methods, so you can add rules later without breaking callers.

### Q4. What is the difference between `private set`, a get-only property and `init`?

**Say this first:** With `private set`, only code inside the class can change the value, at any time. A get-only property can be set only in the constructor. With `init`, any caller can set it, but only while creating the object.

<details>
<summary>Deeper answer</summary>

```csharp
public class Order
{
    public int Id { get; }                   // constructor only
    public string Status { get; private set; } // class changes it later, like Cancel()
    public string Notes { get; init; }       // caller sets it in new Order(...) { Notes = "..." }

    public Order(int id) { Id = id; Status = "New"; }
    public void Cancel() => Status = "Cancelled";
}
```

`init` (C# 9) is useful for DTOs and options classes. It gives the nice object initializer syntax and still keeps the object fixed after creation. It also works with the `with` expression on records.

</details>

**Follow-ups:**
- Is `init` the same as `readonly`?
- Can you use `init` on .NET Framework 4.6.1?

**Avoid saying:** "`init` makes the object fully immutable." Only that property is fixed. If it holds a `List<T>`, callers can still add items to the list.

### Q5. What does the `required` keyword do?

**Say this first:** `required` (C# 11, .NET 7 and later) tells the compiler that the caller must set this property in the object initializer. If they forget, the code does not compile. It is often used together with `init`.

<details>
<summary>Deeper answer</summary>

Before `required`, the only way to force a value was a constructor parameter. With many properties, that made long constructors. `required` keeps the object initializer style and still makes the check.

If a constructor already sets all required members, mark it with `[SetsRequiredMembers]`. Then callers that use that constructor do not need the initializer.

```csharp
public class Product
{
    public required string Sku { get; init; }

    public Product() { }

    [SetsRequiredMembers] // this constructor sets Sku, so callers need nothing more
    public Product(string sku) => Sku = sku;
}
```

`required` is a compile-time check only. Code that uses reflection can still skip it. System.Text.Json reads required members from .NET 7. Check the docs for the exact behaviour in your version.

</details>

**Follow-ups:**
- When would you choose a constructor parameter over `required`?
- Can a `required` property have a `set` instead of `init`? (Yes.)

**Avoid saying:** "`required` checks the value is not null at run time." It only checks that the caller assigned something at compile time.

### Q6. How do you make a class immutable on .NET Framework 4.6.1?

**Say this first:** Use get-only properties and set them in the constructor. Use `readonly` fields for private data. Expose collections as read-only types, like `IReadOnlyList<T>`. There is no `init` or `record` there.

<details>
<summary>Deeper answer</summary>

```csharp
public sealed class Money
{
    public decimal Amount { get; }
    public string Currency { get; }

    public Money(decimal amount, string currency)
    {
        Amount = amount;
        Currency = currency;
    }

    // To "change" it, return a new object
    public Money Add(decimal extra) => new Money(Amount + extra, Currency);
}
```

**Immutable** means the object cannot change after it is created. Immutable objects are safe to share between threads and easy to reason about. `sealed` stops a child class from adding a setter.

</details>

**Follow-ups:**
- How do records help with immutability in .NET 5 and later?
- How do you return a list from a class without letting callers change it?

**Avoid saying:** "`readonly` on a `List<T>` field makes the list read-only." It only stops you assigning a new list. You can still call `Add`.

### Q7. What is the difference between encapsulation and abstraction?

**Say this first:** Encapsulation hides the data and protects it with rules. Abstraction hides the complexity and shows only what the caller needs. Encapsulation is about "how the data is kept safe". Abstraction is about "what the caller sees".

<details>
<summary>Deeper answer</summary>

They work together. In the ATM, the locked vault is encapsulation. The simple "Withdraw cash" screen is abstraction. In C#, encapsulation uses access modifiers and properties. Abstraction uses interfaces and abstract classes. See the [Abstraction](abstraction.md) page for more.

</details>

**Follow-ups:**
- Give an example of both from your project.
- Which access modifiers help encapsulation?

**Avoid saying:** "They are the same thing." Interviewers ask this question to see if you can separate them.

### Q8. What should you never put in a property getter?

**Say this first:** Slow work or side effects. A getter should be fast and should not change state. Do not call the database, an API or a file from a getter. Use a method like `GetTotalAsync()` instead.

<details>
<summary>Deeper answer</summary>

Callers expect reading a property to be cheap, like reading a field. They may read it in a loop. The Visual Studio debugger also runs getters when you hover over an object, so a getter with side effects can change data while you debug. Properties also cannot be `async`. If the work needs `await`, it must be a method.

</details>

**Follow-ups:**
- When is a computed property fine? (For example, `FullName => $"{First} {Last}"`.)
- Can a property throw an exception?

**Avoid saying:** "A getter is the right place to lazy-load from the database." That hides slow calls and causes surprise queries.

## Mistakes in real projects

1. **Public fields on domain classes.** Any code can set wrong values. Fix: make fields private and expose properties or methods with rules.
2. **A setter that calls itself.** `set { Name = value; }` calls the setter again and again until a `StackOverflowException`. Fix: assign to the backing field, `_name = value`, or use `field` in C# 14.
3. **A get-only property that returns a `List<T>`.** Callers cannot replace the list, but they can still call `Add` and `Clear`. Fix: keep a private `List<T>` and return it as `IReadOnlyList<T>`.
4. **Getters and setters for every field with no rules.** The class only looks encapsulated. Fix: remove setters you do not need and add methods that do real work, like `Cancel()`.
5. **Slow work in a getter.** A database call inside a getter runs many times without anyone noticing. Fix: use a method, and make it `async` if it does I/O.

## Compare with

| | Field | Property | Method |
| --- | --- | --- | --- |
| What it is | A stored variable | A pair of get/set methods | A named action |
| Can check rules | No | Yes | Yes |
| Can be in an interface | No | Yes | Yes |
| Can be `ref` or `out` | Yes | No | No |
| Can be `async` | No | No | Yes |
| Best for | Private data | Cheap reads and simple writes | Slow work, actions, I/O |

## Where I used this

- Which class in your project has rules that callers must not break? How did you protect them?
- Did you ever fix a bug caused by a public field or a public setter? What did you change?
- Do your DTOs use `{ get; set; }`, `init` or `required`? Why?
- Did you ever return a list from a class and find that a caller changed it?

## Remember this

- Encapsulation: private data, public members that check rules.
- A property is a pair of methods that looks like a field.
- `private set` = class changes it. Get-only = constructor only. `init` = only while creating.
- `required` (C# 11) makes the caller set it. `field` (C# 14) reaches the hidden backing field.
- .NET Framework 4.6.1 uses C# 7.3, so no `init`, `required` or records there.
