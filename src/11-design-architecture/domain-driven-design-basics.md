# Domain-driven design basics

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

The insurance team says "policy". The developers call it `ContractMaster`. The database table is `tbl_ins_dtl`. In every meeting someone translates between the three names. One day the translation goes wrong, and claims are paid twice.

The rules are also spread out. Some are in stored procedures, some in services and some in JavaScript. Nobody can say where "a policy cannot be cancelled after a claim" is checked.

Domain-driven design (DDD) helps with both. The code uses the words of the business, and each rule has one home.

## The idea in plain words

Think of a hospital. The word "patient" means different things in different rooms. For the doctor, a patient has symptoms and test results. For billing, a patient has an insurance number and unpaid bills. For the ward, a patient has a bed number.

Nobody tries to keep one giant patient file for all rooms. Each department keeps its own file with its own meaning. The patient id connects them.

- Each department is a **bounded context**. It is an area where each word has one clear meaning.
- The words used inside one department are the **ubiquitous language**. Developers and business people use the same words.

**Domain-driven design** means you build the code around the business rules and the business words, and you split a big system by meaning.

The **domain** is the business area your software serves, such as insurance, orders or payroll.

## How it works

DDD has two halves. Interviewers ask about both.

**Strategic design** decides how to split the system:

1. Talk to the business people and collect their words.
2. Find where one word changes its meaning. That is a border between two bounded contexts.
3. Draw a **context map**. It shows which contexts talk to each other and how.
4. Find the **core domain**, the part that makes your company special. Put your best effort there.

**Tactical design** gives you building blocks for the code inside one context:

| Building block | What it is | Example |
| --- | --- | --- |
| Entity | Has an identity. Two are the same if the ids match. | `Order`, `Customer` |
| Value object | Has no identity. Two are the same if all values match. It never changes. | `Money`, `Address` |
| Aggregate | A group of objects saved and checked as one unit | `Order` with its lines |
| Aggregate root | The one entry point to the aggregate | `Order` |
| Repository | Loads and saves whole aggregates | `IOrderRepository` |
| Domain service | A rule that fits no single entity | `TransferService` between two accounts |
| Domain event | Something that happened in the business | `OrderPlaced` |

```mermaid
flowchart LR
    subgraph Sales context
        O[Order - root] --> L[OrderLine]
        O --> M[Money - value object]
    end
    subgraph Billing context
        I[Invoice - root] --> IL[InvoiceLine]
    end
    O -->|OrderPlaced event| I
```

The aggregate is the key idea. Outside code may only call the root. The root checks the rules for everything inside it. So the data is never half right.

## Code you would write at work

A value object with a `record` (C# 9 and later). It checks itself, so a wrong `Money` can never exist:

```csharp
public sealed record Money
{
    public decimal Amount { get; }
    public string Currency { get; }

    public Money(decimal amount, string currency)
    {
        if (amount < 0) throw new ArgumentOutOfRangeException(nameof(amount));
        if (currency is not { Length: 3 }) throw new ArgumentException("Use a code like INR.", nameof(currency));
        (Amount, Currency) = (amount, currency);
    }

    public Money Add(Money other) =>
        other.Currency == Currency
            ? new Money(Amount + other.Amount, Currency)   // returns a new one. It never changes itself.
            : throw new InvalidOperationException("Cannot add two currencies.");
}
```

An aggregate root. All changes go through its methods:

```csharp
public class Order
{
    private readonly List<OrderLine> _lines = new();
    private readonly List<object> _events = new();

    public int Id { get; private set; }
    public OrderStatus Status { get; private set; } = OrderStatus.Draft;
    public IReadOnlyCollection<OrderLine> Lines => _lines.AsReadOnly(); // no Add from outside
    public IReadOnlyCollection<object> DomainEvents => _events.AsReadOnly();

    public void AddLine(int productId, int quantity, Money price)
    {
        if (Status != OrderStatus.Draft) throw new InvalidOperationException("The order is already placed.");
        if (quantity <= 0) throw new ArgumentOutOfRangeException(nameof(quantity));
        _lines.Add(new OrderLine(productId, quantity, price));
    }

    public void Place()
    {
        if (Status != OrderStatus.Draft) throw new InvalidOperationException("The order is already placed.");
        if (_lines.Count == 0) throw new InvalidOperationException("An order needs at least one line.");
        Status = OrderStatus.Placed;
        _events.Add(new OrderPlaced(this));   // others can react later
    }
}

public record OrderPlaced(Order Order);       // holds the order, because the id is not set before the save
```

EF Core maps this with no change to the domain classes:

```csharp
// Infrastructure project
public class OrderConfiguration : IEntityTypeConfiguration<Order>
{
    public void Configure(EntityTypeBuilder<Order> builder)
    {
        builder.HasKey(o => o.Id);
        builder.Ignore(o => o.DomainEvents);           // events are not columns
        builder.HasMany(o => o.Lines).WithOne();       // EF finds the _lines field by its name
    }
}

public class OrderLineConfiguration : IEntityTypeConfiguration<OrderLine>
{
    public void Configure(EntityTypeBuilder<OrderLine> builder) =>
        builder.OwnsOne(l => l.Price, price =>         // value object in the same table
        {
            price.Property(p => p.Amount).HasPrecision(18, 2);
            price.Property(p => p.Currency).HasMaxLength(3);
        });
}
```

`HasPrecision` needs EF Core 5 or later. The `OrderLine` class needs a private empty constructor, so EF Core can create it.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x with EF6 | Value objects map to **complex types**. EF6 cannot map a private backing field for a collection easily. EDMX classes make rich models hard. | "With EF6 we kept rules in entity methods, but the lists were still open." |
| EF Core 2.0 to 7 | **Owned types** (`OwnsOne`) for value objects. EF Core can read and write private fields. | "Owned types let me store Address in the same table." |
| EF Core 8 and later | **Complex types** (`ComplexProperty`) for value objects. They have no hidden key, so they fit better. | "On EF Core 8 I look at ComplexProperty first." |
| C# 7.3 and older | A value object needs hand-written `Equals` and `GetHashCode`. | "We had a ValueObject base class for equality." |
| C# 9 and later | `record` gives equality by value. | "A record is a natural value object." |

## Interview questions

### Q1. What is domain-driven design?

**Say this first:** DDD means the code follows the business. We use the same words as the business people. We split the system into bounded contexts. We put the rules inside the domain classes and not in controllers or SQL.

<details>
<summary>Deeper answer</summary>

The name comes from Eric Evans and his 2003 book. Many people think DDD is about entities, repositories and folders. That is only the tactical half. The strategic half is worth more: common words and clear borders.

You can use parts of it. Many teams use bounded contexts and value objects, and keep simple CRUD for the easy modules.

</details>

**Follow-ups:**
- What is the difference between strategic and tactical design?
- Do you need clean architecture for DDD? (No, but they fit well together.)

**Avoid saying:** "DDD is a folder structure." It starts with talking to the business.

### Q2. What is a bounded context?

**Say this first:** It is an area where each business word has one clear meaning. "Product" in the catalogue has photos and a description. "Product" in the warehouse has weight and shelf number. These are two contexts with two models.

<details>
<summary>Deeper answer</summary>

Each context has its own model, its own code and, if possible, its own tables or schema. They share ids, not classes.

How do you find the borders?

- The same word has different meanings.
- Different teams or departments own the rules.
- The data changes at different times for different reasons.

A bounded context is often a good size for a microservice or for one module in a modular monolith.

</details>

**Follow-ups:**
- Is one bounded context equal to one microservice? (Often, but not always. A context may hold more than one service.)
- How do two contexts share data? (By API calls or events, never by reading the other's tables.)

**Avoid saying:** "It is another name for a microservice." A context is about meaning. A service is about deployment.

### Q3. What is the difference between an entity and a value object?

**Say this first:** An entity has an identity that stays the same when its data changes. A value object is only its values, and it never changes. A customer is an entity. An address or an amount of money is a value object.

<details>
<summary>Deeper answer</summary>

Two customers named "Priya Sharma" are two people, because the ids are different. Two ₹500 notes are equal for shopping. You care about the value, not the note.

Good points of value objects:

- They check themselves in the constructor.
- They are safe to share, because they do not change.
- They remove **primitive obsession**. That is the habit of using plain `string` and `decimal` for everything. With `Money`, nobody adds rupees to dollars.

The same thing can be either one. For the Reserve Bank, each note has a serial number, so it is an entity. It depends on the context.

</details>

**Follow-ups:**
- How do you store a value object with EF Core?
- Should a value object be a `record` or a `struct`?

**Avoid saying:** "A value object is a C# value type." The names are close, but a value object can be a class.

### Q4. What is an aggregate and an aggregate root?

**Say this first:** An aggregate is a group of objects that must be correct together. The root is the only object that outside code can use. An order and its lines are one aggregate, and the order is the root.

<details>
<summary>Deeper answer</summary>

The rules for aggregates:

1. Outside code calls the root only. It never edits an `OrderLine` directly.
2. Load and save the whole aggregate together.
3. One transaction changes one aggregate.
4. Point to other aggregates by id: `CustomerId`, not `Customer`.
5. Keep it small. A big aggregate means more locks and more conflicts.

If a rule needs two aggregates, use a domain event. The second one then changes a moment later. If the business cannot accept that delay, they may be one aggregate.

Put a [`rowversion` column](../06-data/concurrency-rowversion-and-optimistic-locking.md) on the root. Then two users cannot overwrite each other's changes.

</details>

**Follow-ups:**
- Should `Customer` hold a list of all its orders? (No. It could be thousands. Query them when you need them.)
- Is there one repository per table? (No. One per aggregate root.)

**Avoid saying:** "An aggregate is an aggregate function like SUM." The interviewer is asking about DDD.

### Q5. What is an anemic domain model? Is it bad?

**Say this first:** It is an entity with only get and set, and no behaviour. All the rules sit in service classes. For simple CRUD this is fine. For complex rules it is risky, because any code can put the entity in a wrong state.

<details>
<summary>Deeper answer</summary>

```csharp
// Anemic: anyone can write this anywhere, and no rule is checked.
order.Status = OrderStatus.Cancelled;

// Rich: the rule runs every time.
order.Cancel();
```

With the anemic style, the check "a shipped order cannot be cancelled" must be repeated in each service. One day someone forgets.

Fix it slowly. Make one setter private, add a method for it, and fix the compiler errors. You do not need a rewrite.

</details>

**Follow-ups:**
- How do you add behaviour to entities generated by EDMX? (Partial classes.)
- Where do you put a rule that needs the database? (In a domain service or the use case.)

**Avoid saying:** "Anemic models are always wrong." Most CRUD screens do not need more.

### Q6. What are domain events? How are they different from integration events?

**Say this first:** A domain event says that something happened inside one context, like `OrderPlaced`. An integration event tells other systems about it through a broker. Domain events stay in the process. Integration events cross the network.

<details>
<summary>Deeper answer</summary>

| | Domain event | Integration event |
| --- | --- | --- |
| Who listens | Same context | Other services |
| Travels by | Memory | Azure Service Bus or another broker |
| Transaction | Can share the same one | Separate |
| Shape | Can hold domain objects | A small, stable contract with a version |

A common flow: `SaveChangesAsync` collects the domain events from the tracked entities and calls the handlers. One handler writes an integration event to the outbox table. A job sends it later.

If handlers must share the transaction, run them before the save. If they send emails, run them after the commit.

</details>

**Follow-ups:**
- Do you raise events before or after `SaveChanges`?
- Why should an event name be in the past tense? (Because it already happened. A command is a request and can be refused.)

**Avoid saying:** "I send the domain entity to Service Bus." Other teams would then depend on your private classes.

### Q7. When would you not use DDD?

**Say this first:** For simple CRUD, reports or data import tools. DDD pays back when the rules are complex and business experts are ready to talk with us. Without them, we only get extra classes.

<details>
<summary>Deeper answer</summary>

Sort the parts of your system into three types:

- **Core domain:** what makes the company money. Use full DDD here.
- **Supporting domain:** needed but not special. Keep the code simple.
- **Generic domain:** the same for everyone, like login, email and payments. Buy it or use a library.

Saying "I would use DDD only for claims and use plain CRUD for master data" is a strong answer.

</details>

**Follow-ups:**
- What is the core domain of your product?
- How do you start DDD in an old project? (Pick one module, agree on the words, and put an anti-corruption layer around it.)

**Avoid saying:** "We used DDD for the whole application" with no reason. It sounds like you followed a trend.

## Mistakes in real projects

1. **One `Customer` class for the whole company.** It has 120 fields, and every team is afraid to change it. Fix: one model per context, linked by id.
2. **Giant aggregates.** `Customer` loads all orders, payments and tickets. Saves are slow, and users get conflict errors. Fix: small aggregates that point to each other by id.
3. **Public setters and public lists.** `order.Lines.Add(...)` skips all rules. Fix: private setters and `IReadOnlyCollection`.
4. **A repository for each table.** `OrderLineRepository` saves lines without the order's checks. Fix: a repository only for the root.
5. **Two contexts reading the same tables.** A column change by one team breaks the other. Fix: share data by API or events.

## Compare with

| | DDD | Clean architecture | CRUD style |
| --- | --- | --- | --- |
| Main question | What does the business mean, and where are the borders? | Which code may depend on which? | How do I save this form? |
| Focus | Rules and words | Direction of references | Speed of delivery |
| Rules live in | Entities and value objects | Domain and use cases | Services or SQL |
| Best for | Complex business rules | Long-living apps | Simple data entry |

## Where I used this

- Name one word in your product that means two things to two teams.
- Which entity in your project has the most rules? Are they inside the class or spread out?
- Which values in your code are plain strings but have rules: PAN, GST number, email, money?
- Did a data bug ever happen because some code changed a status without a check?

## Remember this

- DDD starts with words and borders, not with folders.
- Bounded context: one area, one meaning for each word.
- Entity = identity. Value object = values only, never changes.
- Aggregate: change it only through its root, one aggregate per transaction.
- Use DDD for the core domain. Keep the rest simple.
