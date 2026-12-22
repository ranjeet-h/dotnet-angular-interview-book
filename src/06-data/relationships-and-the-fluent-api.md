# Relationships and the Fluent API

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You add an `Employee` table with a `ManagerId` that points to another employee. You also add `Orders` and `Payments`, which both point to `Customers` and to each other. The migration fails with "Introducing FOREIGN KEY constraint may cause cycles or multiple cascade paths."

Or you delete one customer, and EF quietly deletes 3,000 orders with it. Both cases come from relationship rules that EF picked for you. Interviewers ask about this to see if you can control the mapping instead of hoping the defaults are right.

## The idea in plain words

Think of a school register. Each student row has a class number. Many students point to one class. The class does not list its students. You find them by looking for rows with that class number.

- The class is the **principal**, the side that is pointed to.
- The student is the **dependent**, the side that holds the pointer.
- The class number on the student row is the **foreign key**.
- If the school closes a class, it must decide: move the students, remove them, or refuse to close. That is the **delete behaviour**.

A **relationship** in EF links two entities through a foreign key. A **navigation property** is a C# property that lets you move from one entity to the related one, such as `order.Customer` or `customer.Orders`. The **Fluent API** is C# code in `OnModelCreating` that tells EF exactly how entities, keys and relationships map to the database.

## How it works

EF builds its model from three sources. Later ones win over earlier ones:

1. **Conventions.** EF guesses from names. A property called `Id` or `CustomerId` in class `Customer` becomes the key. A property `CustomerId` next to a `Customer` navigation becomes the foreign key.
2. **Data annotations.** Attributes on classes and properties, such as `[Key]`, `[Required]`, `[MaxLength(100)]` and `[ForeignKey]`.
3. **Fluent API.** Code in `OnModelCreating`. It can do everything annotations can, and more.

The three relationship types:

| Type | Example | How the tables look |
| --- | --- | --- |
| One-to-many | One customer, many orders | `Orders.CustomerId` points to `Customers.Id` |
| One-to-one | One user, one profile | `UserProfiles.UserId` is unique and points to `Users.Id` |
| Many-to-many | Students and courses | A join table `StudentCourses (StudentId, CourseId)` |

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_LINE : contains
    PRODUCT ||--o{ ORDER_LINE : "is in"
    EMPLOYEE |o--o{ EMPLOYEE : manages
```

**Required or optional.** The foreign key type decides it:

- `int CustomerId` (not nullable): the relationship is **required**. Every order must have a customer.
- `int? ManagerId` (nullable): the relationship is **optional**. An employee may have no manager.

**Delete behaviour.** When you delete a principal, what happens to its dependents?

| `DeleteBehavior` | What happens | EF Core default for |
| --- | --- | --- |
| `Cascade` | Dependents are deleted too | Required relationships |
| `ClientSetNull` | EF sets loaded dependents' FK to NULL; the database does nothing | Optional relationships |
| `SetNull` | The database sets the FK to NULL | (set it yourself) |
| `Restrict` / `NoAction` | The delete fails if dependents exist | (set it yourself) |

## Code you would write at work

**Entities.** EF Core 6 and later. The same classes work in EF6 if navigations are `virtual` for lazy loading:

```csharp
public class Customer
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public List<Order> Orders { get; set; } = new();   // collection navigation
}

public class Order
{
    public int Id { get; set; }
    public int CustomerId { get; set; }                  // FK; not nullable = required
    public Customer Customer { get; set; } = null!;      // reference navigation
    public decimal Total { get; set; }
}
```

**One configuration class per entity.** This keeps `OnModelCreating` small:

```csharp
// EF Core 2.2 and later for ApplyConfigurationsFromAssembly
public class OrderConfiguration : IEntityTypeConfiguration<Order>
{
    public void Configure(EntityTypeBuilder<Order> b)
    {
        b.ToTable("Orders", "sales");
        b.Property(o => o.Total).HasPrecision(18, 2);          // decimal(18,2), EF Core 5+
        b.HasOne(o => o.Customer)
         .WithMany(c => c.Orders)
         .HasForeignKey(o => o.CustomerId)
         .OnDelete(DeleteBehavior.Restrict);                  // never delete orders by accident
        b.HasIndex(o => o.CustomerId);
    }
}

// In the DbContext
protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    modelBuilder.ApplyConfigurationsFromAssembly(typeof(ShopContext).Assembly);
}
```

**One-to-one, self-reference and many-to-many:**

```csharp
// One-to-one: the generic HasForeignKey<T> says which side holds the FK
modelBuilder.Entity<User>()
    .HasOne(u => u.Profile).WithOne(p => p.User)
    .HasForeignKey<UserProfile>(p => p.UserId);

// Self-reference: an employee's manager is another employee
modelBuilder.Entity<Employee>()
    .HasOne(e => e.Manager).WithMany(m => m.Reports)
    .HasForeignKey(e => e.ManagerId)                  // int? ManagerId
    .OnDelete(DeleteBehavior.Restrict);               // SQL Server forbids cascade cycles here

// Many-to-many with no join class (EF Core 5 and later); EF names the join table
modelBuilder.Entity<Student>()
    .HasMany(s => s.Courses).WithMany(c => c.Students)
    .UsingEntity(j => j.ToTable("StudentCourses"));
```

**The same one-to-many in EF6 Fluent API** (.NET Framework 4.x):

```csharp
protected override void OnModelCreating(DbModelBuilder modelBuilder)
{
    modelBuilder.Entity<Order>()
        .HasRequired(o => o.Customer)          // EF6 uses HasRequired / HasOptional
        .WithMany(c => c.Orders)
        .HasForeignKey(o => o.CustomerId)
        .WillCascadeOnDelete(false);

    // EF6 pluralizes table names by convention; many teams turn it off
    modelBuilder.Conventions.Remove<PluralizingTableNameConvention>();
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| EF6 on .NET Framework 4.x | `DbModelBuilder`. `HasRequired`, `HasOptional`, `HasMany`, then `WithMany`, `WithRequired`, `WithOptional`. `WillCascadeOnDelete`. Many-to-many with `Map(m => m.MapLeftKey(...))`. Config classes inherit `EntityTypeConfiguration<T>`. Table names pluralized. | "In EF6 we used HasRequired and WithMany, and turned off the pluralizing convention." |
| EF Core 1.x to 3.x | `ModelBuilder`. `HasOne` and `HasMany`, then `WithOne` and `WithMany`. `OnDelete(DeleteBehavior...)`. Many-to-many needs an explicit join entity. `IEntityTypeConfiguration<T>` from 2.0. Owned types from 2.0. | "Early EF Core had no many-to-many without a join class." |
| EF Core 5 | Many-to-many with **skip navigations**, no join class needed. TPT inheritance. `HasPrecision`. `[Index]` attribute. | "From EF Core 5, many-to-many works like EF6 again." |
| EF Core 6 and 7 | `[Precision]` attribute (6). TPC inheritance and `[PrimaryKey]` attribute for composite keys (7). | "Composite keys can now be an attribute, but I still prefer Fluent API." |
| EF Core 8 to 10 and later | Complex types (8) for value objects without a key. Relationship mapping is stable. | "The core relationship API has not changed since EF Core 5." |

## Interview questions

### Q1. What is the Fluent API, and how is it different from data annotations?

**Say this first:** Both tell EF how to map classes to tables. Data annotations are attributes on the class, such as `[Required]` and `[MaxLength]`. The Fluent API is code in `OnModelCreating`. It can do everything annotations can and more, such as composite keys, delete behaviour and many-to-many tables. If both set the same thing, the Fluent API wins.

<details>
<summary>Deeper answer</summary>

Order of precedence: Fluent API overrides annotations, and annotations override conventions.

When I use which:

- **Annotations:** simple rules that also help validation, such as `[Required]` and `[StringLength]`. ASP.NET model validation reads them too.
- **Fluent API:** everything about the database shape. It keeps entity classes clean, so the domain classes do not depend on EF.

Some things need the Fluent API, or did for a long time:

- composite keys (before EF Core 7)
- delete behaviour and alternate keys
- value conversions and query filters
- owned types and table splitting

</details>

**Follow-ups:**
- Where do you keep Fluent API code in a big project? (`IEntityTypeConfiguration<T>` classes)
- Can you put a composite key on with annotations?

**Avoid saying:** "Data annotations are the newer way." Both have existed since EF 4.1. They solve different needs.

### Q2. How do you configure a one-to-many relationship?

**Say this first:** The dependent gets a foreign key property and a reference navigation. The principal gets a collection navigation. EF often finds this by convention. To be explicit, I write `HasOne(o => o.Customer).WithMany(c => c.Orders).HasForeignKey(o => o.CustomerId)`.

<details>
<summary>Deeper answer</summary>

You can start from either side. This is the same relationship:

```csharp
modelBuilder.Entity<Customer>()
    .HasMany(c => c.Orders).WithOne(o => o.Customer)
    .HasForeignKey(o => o.CustomerId);
```

If you leave out the FK property, EF creates a **shadow property**, a column that exists in the model but not in your class. Most teams prefer a real FK property. It lets you set the relationship with an ID, without loading the customer.

</details>

**Follow-ups:**
- What is a shadow property?
- How do you make the relationship optional?

**Avoid saying:** "You need navigation properties on both sides." One navigation, or even none, is enough.

### Q3. How do you configure a many-to-many relationship?

**Say this first:** In EF Core 5 and later, I give both classes a collection of the other, and EF creates the join table. If the join table needs extra columns, such as `EnrolledOn`, I create a join entity and two one-to-many relationships. In EF6, I use `HasMany().WithMany().Map(...)`.

<details>
<summary>Deeper answer</summary>

With extra data, the join is a real entity:

```csharp
public class Enrollment
{
    public int StudentId { get; set; }
    public int CourseId { get; set; }
    public DateTime EnrolledOn { get; set; }   // the reason we need a class
    public Student Student { get; set; } = null!;
    public Course Course { get; set; } = null!;
}

modelBuilder.Entity<Enrollment>().HasKey(e => new { e.StudentId, e.CourseId }); // composite key
```

EF Core 1.x to 3.x always needed such a class, even with no extra data.

</details>

**Follow-ups:**
- What is a composite key, and how do you set it?
- What is a skip navigation?

**Avoid saying:** "EF Core cannot do many-to-many." It can since EF Core 5.

### Q4. What is cascade delete, and what are the delete behaviours?

**Say this first:** Cascade delete means deleting a parent also deletes its children. In EF Core, required relationships cascade by default. Optional relationships default to `ClientSetNull`. I often set `Restrict` or `NoAction` on important data like orders, so nothing is deleted by accident.

<details>
<summary>Deeper answer</summary>

There are two places a delete can act:

- **In the database.** `Cascade` and `SetNull` create a foreign key with `ON DELETE CASCADE` or `ON DELETE SET NULL`. SQL Server does it, even for rows EF never loaded.
- **In the change tracker.** `ClientSetNull` and `ClientCascade` act only on entities that are loaded. The database foreign key has no action.

Many business apps use **soft delete** instead. They set an `IsDeleted` flag and hide those rows with a global query filter, `HasQueryFilter(o => !o.IsDeleted)`. Then nothing is really deleted.

</details>

**Follow-ups:**
- What is the difference between `Restrict` and `NoAction`? (on SQL Server both create a foreign key with no action; they differ only in how EF treats loaded dependents)
- How do you implement soft delete in EF Core?

**Avoid saying:** "Cascade delete is always off in EF." For required relationships it is on by default.

### Q5. What does "may cause cycles or multiple cascade paths" mean?

**Say this first:** SQL Server does not allow two cascade paths that reach the same table, or a cascade that loops back. For example, `Payments` cascades from both `Customers` and `Orders`, and orders also cascade from customers. The fix is to set one of those relationships to `Restrict` or `NoAction` in the Fluent API.

<details>
<summary>Deeper answer</summary>

```csharp
modelBuilder.Entity<Payment>()
    .HasOne(p => p.Customer).WithMany()
    .HasForeignKey(p => p.CustomerId)
    .OnDelete(DeleteBehavior.NoAction);   // only the path through Orders cascades
```

Self-references hit the same rule. An `Employee.ManagerId` that cascades to `Employee` is a cycle. So it must be `Restrict` or `NoAction`. Then you handle child rows in code, or in a stored procedure.

</details>

**Follow-ups:**
- Do other databases have the same limit? (PostgreSQL allows multiple cascade paths)

**Avoid saying:** "Make the FK nullable to fix it." The error is about cascade paths, not nulls. Change the delete behaviour.

### Q6. How do you configure a one-to-one relationship?

**Say this first:** I use `HasOne(...).WithOne(...)` and tell EF which side holds the foreign key with `HasForeignKey<T>`. EF puts a unique index on that FK, so each principal has at most one dependent. Often the dependent's primary key is also its foreign key.

<details>
<summary>Deeper answer</summary>

With one-to-one, EF cannot always guess which side is the dependent. That is why `HasForeignKey` takes a type argument.

Common designs:

- `UserProfiles.UserId` as both primary key and foreign key. This is the strictest one-to-one.
- A separate `Id` and a unique `UserId`.
- **Table splitting:** two entities share one table, to load big columns only when needed.
- **Owned type:** `OwnsOne(c => c.Address)` stores address columns in the `Customers` table, with no key of their own.

</details>

**Follow-ups:**
- What is an owned type?
- When would you use table splitting?

**Avoid saying:** "One-to-one needs a join table." It needs only a unique foreign key.

### Q7. How does EF map inheritance? What are TPH, TPT and TPC?

**Say this first:** TPH means table per hierarchy: one table for all types, with a discriminator column. TPT means table per type: a base table plus one table per child type, joined by key. TPC means table per concrete type: one full table per non-abstract class. EF Core uses TPH by default.

<details>
<summary>Deeper answer</summary>

| Strategy | Tables | Speed | Downside |
| --- | --- | --- | --- |
| TPH | One | Fastest, no joins | Many nullable columns |
| TPT (EF Core 5+) | Base + one per type | Slower, joins on every query | Complex SQL |
| TPC (EF Core 7+) | One per concrete type | Fast for one type | Queries across types use UNION; keys must be unique across tables |

EF6 supports all three. In EF Core, set them with `UseTptMappingStrategy()` or `UseTpcMappingStrategy()` on the base type.

</details>

**Follow-ups:**
- What is a discriminator column?
- Which would you pick for `CardPayment` and `UpiPayment`, and why?

**Avoid saying:** "EF Core does not support inheritance." It has supported TPH from the start.

### Q8. What conventions does EF use to find keys and foreign keys?

**Say this first:** A property named `Id` or `<ClassName>Id` becomes the primary key. If it is an `int` or `long`, it becomes an identity column on SQL Server. A property named `<NavigationName>Id` or `<PrincipalClass>Id` next to a navigation becomes the foreign key. Non-nullable FKs make the relationship required.

<details>
<summary>Deeper answer</summary>

Other conventions worth knowing:

- **Table names:** EF Core uses the `DbSet` property name, such as `Orders`. EF6 pluralizes the class name.
- **Strings:** `nvarchar(max)` unless you set a max length. Always set lengths, so columns can be indexed.
- **Decimals:** EF Core warns if you do not set precision, and SQL Server uses `decimal(18,2)`.
- **Nullable reference types:** in a project with nullable enabled, `string Name` becomes NOT NULL and `string? Name` becomes NULL.

</details>

**Follow-ups:**
- Why should you set `HasMaxLength` on strings?
- How do nullable reference types change the mapping?

**Avoid saying:** "EF needs `[Key]` on every class." Conventions find `Id` without it.

## Mistakes in real projects

1. **Default cascade delete on business data.** Deleting a customer deletes years of orders. Fix: `OnDelete(DeleteBehavior.Restrict)` or soft delete.
2. **Strings with no max length.** Every text column becomes `nvarchar(max)` and cannot be a normal index key. Fix: `HasMaxLength` or `[MaxLength]` on every string.
3. **A 2,000-line `OnModelCreating`.** Hard to read and merge. Fix: one `IEntityTypeConfiguration<T>` per entity and `ApplyConfigurationsFromAssembly`.
4. **Two navigations EF cannot pair.** An `Order` has `CreatedBy` and `ApprovedBy`, both pointing to `User`. EF creates confusing extra keys. Fix: configure each with `HasOne(...).WithMany(...)` and name the FK, or use `[InverseProperty]`.
5. **No index on foreign keys in a scaffolded or hand-written schema.** Joins and deletes scan the child table. Fix: EF Core adds FK indexes by convention, so check scripts that DBAs write by hand too.

## Compare with

| | Data annotations | Fluent API |
| --- | --- | --- |
| Where | Attributes on classes | `OnModelCreating` or config classes |
| Power | Common cases only | Everything |
| Composite key | `[PrimaryKey]` from EF Core 7 only | `HasKey(x => new { x.A, x.B })` |
| Delete behaviour | Limited | `OnDelete(...)` |
| Also used by MVC validation | Yes, for `[Required]` and lengths | No |
| Precedence | Lower | Higher; wins on conflict |

## Where I used this

- Which relationships in your project have cascade delete? Did that ever surprise anyone?
- Did you hit the "multiple cascade paths" error? Which relationship did you change?
- Where does your team keep mapping: annotations, one big `OnModelCreating`, or config classes?
- Have you mapped a self-referencing table, such as employees and managers or a category tree?

## Remember this

- Principal = pointed to. Dependent = holds the foreign key.
- Fluent API > data annotations > conventions.
- Non-nullable FK = required = cascade delete by default in EF Core. Set `Restrict` for important data.
- SQL Server forbids multiple cascade paths and cycles. Fix with `NoAction` or `Restrict`.
- Many-to-many without a join class: EF6 and EF Core 5+. TPH is the default inheritance mapping.
