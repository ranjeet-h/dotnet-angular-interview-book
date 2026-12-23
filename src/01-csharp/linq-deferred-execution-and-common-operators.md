# LINQ: deferred execution and common operators

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A developer writes `var pending = db.Orders.Where(o => o.Status == "Pending");`. Then the code checks `pending.Count()` and loops over `pending`. The logs show three SQL queries, not one. On another screen, a list shows an order that was added after the query was written.

Both surprises have one cause: **deferred execution**. A LINQ query is a recipe, not a result. It runs each time you use it. Interviewers ask about this in almost every .NET round. They also ask you to pick the right operator, such as `First` or `Single`, and `Select` or `SelectMany`.

## The idea in plain words

Think of ordering food on a **Swiggy or Zomato cart**.

- Adding items, picking "less spicy" and choosing a restaurant is like writing `Where`, `Select` and `OrderBy`. You are only building the order.
- Nothing is cooked until you press **"Place order"**. That button is `ToList()`, `First()`, `Count()` or a `foreach` loop.
- If you press "Place order" twice, you get two deliveries. If the menu price changed before you pressed it, you pay the new price.

**LINQ** (Language Integrated Query) is a set of methods for querying data in C#. It works on lists, arrays, XML and databases. **Deferred execution** means the query runs only when you ask for its results, not when you write it.

## How it works

1. LINQ methods are **extension methods** on `IEnumerable<T>` (in the `Enumerable` class) and on `IQueryable<T>` (in the `Queryable` class). An extension method is a static method you can call as if it belonged to the type.
2. Methods that return a sequence, like `Where`, `Select` and `OrderBy`, are **deferred**. They return a query object and do no work yet.
3. Methods that return one value or a real collection are **immediate**. Examples: `ToList`, `ToArray`, `ToDictionary`, `Count`, `Sum`, `First`, `Any`, `Max`. They run the query at once.
4. A `foreach` loop over a deferred query also runs it.
5. Every time you run a deferred query, it reads the source again. So it sees the latest data, and it repeats the work.
6. Some deferred operators **stream**: they give the first item before reading the whole source. `Where`, `Select` and `Take` stream.
7. Others **buffer**: they must read the whole source first. `OrderBy`, `GroupBy` and `Reverse` buffer. They still wait until you ask for results.
8. On an `IQueryable<T>` from Entity Framework, the whole chain becomes one SQL query when it runs.

```mermaid
flowchart LR
    A[Source: List or DbSet] --> B["Where (deferred)"]
    B --> C["OrderBy (deferred)"]
    C --> D["Select (deferred)"]
    D --> E{"Ask for results: ToList, First, Count, foreach"}
    E --> F[Query runs now and reads the source]
```

Operators grouped by job. The last column says if the operator is deferred (D) or immediate (I):

| Job | Operators | D or I |
| --- | --- | --- |
| Filter | `Where`, `OfType` | D |
| Project (shape each item) | `Select`, `SelectMany` | D |
| Sort | `OrderBy`, `OrderByDescending`, `ThenBy`, `ThenByDescending`, `Reverse` | D |
| Group | `GroupBy` | D |
| Group into a lookup | `ToLookup` | I |
| Join | `Join`, `GroupJoin`, `Zip` | D |
| Set | `Distinct`, `Union`, `Intersect`, `Except` | D |
| Page | `Skip`, `Take`, `SkipWhile`, `TakeWhile` | D |
| Pick one item | `First`, `FirstOrDefault`, `Single`, `SingleOrDefault`, `Last`, `ElementAt` | I |
| Yes or no | `Any`, `All`, `Contains` | I |
| Calculate | `Count`, `Sum`, `Min`, `Max`, `Average`, `Aggregate` | I |
| Convert | `ToList`, `ToArray`, `ToDictionary` | I |
| Change the type | `Cast`, `AsEnumerable`, `AsQueryable` | D |

## Code you would write at work

**Deferred execution in action.** Works on .NET Framework 3.5 and later:

```csharp
var numbers = new List<int> { 1, 2, 3 };

var query = numbers.Where(n => n > 1);   // nothing runs here; this is only the recipe
numbers.Add(4);

Console.WriteLine(string.Join(",", query)); // 2,3,4: the query ran now and saw the 4

var snapshot = numbers.Where(n => n > 1).ToList(); // ToList runs it now and stores the result
numbers.Add(5);
Console.WriteLine(snapshot.Count);          // 3: the list does not change later
```

**A captured variable is read when the query runs, not when it is written:**

```csharp
int minimum = 1;
var bigOnes = numbers.Where(n => n > minimum);
minimum = 3;
Console.WriteLine(string.Join(",", bigOnes)); // 4,5: it used minimum = 3
```

**A typical report query.** On EF6 or EF Core, this becomes one `GROUP BY` query in SQL Server:

```csharp
var salesByCity = await db.Orders
    .Where(o => o.OrderDate >= fromDate)                 // WHERE
    .GroupBy(o => o.City)                                 // GROUP BY City
    .Select(g => new CitySales
    {
        City = g.Key,
        OrderCount = g.Count(),
        Total = g.Sum(o => o.Total)
    })
    .OrderByDescending(x => x.Total)                      // ORDER BY Total DESC
    .ToListAsync();                                       // the query runs here, once
```

**SelectMany flattens lists of lists:**

```csharp
// Each order has a list of lines. SelectMany gives one flat list of all lines.
List<OrderLine> allLines = orders.SelectMany(o => o.Lines).ToList();

// Select would give a list of lists instead: IEnumerable<List<OrderLine>>
var nested = orders.Select(o => o.Lines);
```

**A left join with query syntax.** `GroupJoin` plus `DefaultIfEmpty` works on every version and in EF:

```csharp
var customersWithOrders =
    from c in db.Customers
    join o in db.Orders on c.Id equals o.CustomerId into custOrders
    from o in custOrders.DefaultIfEmpty()               // keep customers with no orders
    select new
    {
        c.Name,
        OrderId = o == null ? (int?)null : o.Id         // ?. is not allowed inside EF expressions
    };
```

**Pick the right "get one" method:**

```csharp
var order = orders.FirstOrDefault(o => o.Id == id);   // null if not found
if (order == null) return NotFound();

var user = users.Single(u => u.Email == email);        // throws if 0 or more than 1: email must be unique

bool hasOverdue = invoices.Any(i => i.DueDate < today); // stops at the first match
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 3.5 (C# 3) | LINQ arrives with lambdas, extension methods, anonymous types, query syntax and `IQueryable`. | "LINQ came in .NET 3.5." |
| .NET Framework 4.0 | `Zip` and PLINQ (`AsParallel`). | "PLINQ runs LINQ on many cores with `AsParallel()`." |
| .NET Framework 4.7.1 and 4.7.2 | `Append` and `Prepend` in 4.7.1. `ToHashSet` in 4.7.2. Not on 4.6.1. | "On 4.6.1 I write `new HashSet<T>(items)` because `ToHashSet` is not there." |
| .NET Core 2.0 and later | `SkipLast` and `TakeLast`. Never added to .NET Framework. | "`TakeLast` is Core only." |
| .NET 6 | `DistinctBy`, `UnionBy`, `IntersectBy`, `ExceptBy`, `MinBy`, `MaxBy`, `Chunk`, `TryGetNonEnumeratedCount`. `FirstOrDefault` can take a default value. | "Since .NET 6, `DistinctBy` and `MaxBy` save a lot of code." |
| .NET 7 | `Order()` and `OrderDescending()` sort by the item itself. | "`Order()` replaces `OrderBy(x => x)`." |
| .NET 9 | `CountBy`, `AggregateBy` and `Index`. | "`CountBy` counts items per key without a full `GroupBy`." |
| .NET 10 | `LeftJoin` and `RightJoin` operators, so a left join no longer needs `GroupJoin` and `DefaultIfEmpty`. Check the official release notes for the full list. | "In .NET 10, LINQ has a real `LeftJoin`." |
| .NET 11 | A `FullJoin` method, which keeps unmatched items from both sides. | "`FullJoin` is new in .NET 11. Check the docs for your version." |

## Interview questions

### Q1. What is deferred execution in LINQ?

**Say this first:** A LINQ query does not run when you write it. It runs when you ask for the results, with `ToList()`, `First()`, `Count()` or a `foreach`. Each time you use the query, it runs again on the current data.

<details>
<summary>Deeper answer</summary>

```csharp
var list = new List<int> { 1, 2, 3 };
var q = list.Where(x => x > 1);
list.Add(10);
Console.WriteLine(q.Count());   // 3: the items 2, 3 and 10
```

Good points: you can build a query step by step, and nothing runs until needed. With EF, you can add filters in `if` blocks, and EF still sends one SQL query.

Risks: the query may run many times. The data may change between runs. Errors appear when the query runs, not where you wrote it. Captured variables are read at run time.

To run it once and keep the result, call `ToList()` or `ToArray()`.

</details>

**Follow-ups:**
- Which operators are not deferred?
- What happens if the `DbContext` is disposed before the query runs? (it throws when you finally loop)

**Avoid saying:** "LINQ is lazy, so it is always faster." Running a query many times is slower.

### Q2. Which LINQ operators run immediately?

**Say this first:** Operators that return a single value or a real collection run at once. That includes `ToList`, `ToArray`, `ToDictionary`, `ToLookup`, `Count`, `Sum`, `Max`, `First`, `Single`, `Any` and `All`. Operators that return a sequence, like `Where` and `Select`, are deferred.

<details>
<summary>Deeper answer</summary>

An easy rule: look at the return type. If it is `IEnumerable<T>` or `IQueryable<T>`, it is deferred. If it is a number, a `bool`, one item, a `List<T>` or a `Dictionary`, it is immediate.

`GroupBy` is deferred, but `ToLookup` is immediate. They give similar results: a set of keys, each with its items.

`OrderBy` is deferred, but it **buffers**. When you ask for the first item, it must read and sort every item first.

</details>

**Follow-ups:**
- What is the difference between `GroupBy` and `ToLookup`?
- Is `AsEnumerable()` immediate? (no, it only changes the type; later steps run in memory)

**Avoid saying:** "All LINQ methods are deferred." Many are immediate.

### Q3. What is the difference between First, FirstOrDefault, Single and SingleOrDefault?

**Say this first:** `First` returns the first match and throws if there is none. `FirstOrDefault` returns `null` or the default value if there is none. `Single` expects exactly one match and throws if there are zero or more than one. `SingleOrDefault` allows zero, but still throws if there is more than one.

<details>
<summary>Deeper answer</summary>

| Method | 0 matches | 1 match | 2 or more matches |
| --- | --- | --- | --- |
| `First` | Throws | Returns it | Returns the first |
| `FirstOrDefault` | Default (`null`, `0`) | Returns it | Returns the first |
| `Single` | Throws | Returns it | Throws |
| `SingleOrDefault` | Default | Returns it | Throws |

The exception is `InvalidOperationException`, with "Sequence contains no elements" or "more than one element".

Use `Single` when there must be exactly one, like a lookup by a unique email. It catches data bugs. `First` is a bit faster, because it can stop at the first match. In EF Core, `First` becomes `TOP(1)` and `Single` becomes `TOP(2)`, so EF can tell if there is more than one.

Without `OrderBy`, "first" means whatever order SQL Server returns. That order is not guaranteed.

</details>

**Follow-ups:**
- What does `FirstOrDefault` return for an `int` list with no match? (0, which can hide a bug)
- How do you give your own default? (.NET 6 and later: `FirstOrDefault(predicate, defaultValue)`)

**Avoid saying:** "Single and First are the same, Single is just stricter about style." `Single` checks for duplicates.

### Q4. Which is better: Any() or Count() > 0?

**Say this first:** `Any()` is better when you only need to know if something exists. It stops at the first item. `Count()` may read every item. With EF, `Any()` becomes `EXISTS` in SQL, which SQL Server can stop early.

<details>
<summary>Deeper answer</summary>

For a `List<T>` or an array, use the `Count` property or `Length`. They are instant, with no LINQ call.

For a plain `IEnumerable<T>`, `Count()` loops through everything, unless the source is a collection that already knows its count. `Any()` reads one item at most.

In SQL: `db.Orders.Any(o => o.Status == "Pending")` becomes roughly `SELECT CASE WHEN EXISTS (SELECT 1 FROM Orders WHERE ...) THEN 1 ELSE 0 END`. `Count()` becomes `SELECT COUNT(*) ...`, which must count every matching row.

</details>

**Follow-ups:**
- What does `All()` return for an empty list? (`true`)

**Avoid saying:** "They are the same, the compiler optimises it." They can do very different amounts of work.

### Q5. What is the difference between Select and SelectMany?

**Say this first:** `Select` turns each item into one new item. `SelectMany` turns each item into a list and then flattens all the lists into one. If each order has many lines, `Select` gives a list of lists, and `SelectMany` gives one list of lines.

<details>
<summary>Deeper answer</summary>

```csharp
var classes = new[]
{
    new { Name = "A", Students = new[] { "Ravi", "Asha" } },
    new { Name = "B", Students = new[] { "Kiran" } }
};

var nested = classes.Select(c => c.Students);     // 2 items: [Ravi, Asha] and [Kiran]
var flat = classes.SelectMany(c => c.Students);   // 3 items: Ravi, Asha, Kiran
```

In query syntax, two `from` clauses compile to `SelectMany`. In EF, `SelectMany` over a navigation property becomes a SQL `JOIN`.

</details>

**Follow-ups:**
- How do you keep the parent with each child? (`SelectMany(c => c.Students, (c, s) => new { c.Name, Student = s })`)

**Avoid saying:** "SelectMany selects many columns." It flattens nested sequences.

### Q6. How does GroupBy work? How is it different from ToLookup?

**Say this first:** `GroupBy` splits items into groups by a key. Each group has a `Key` and the items for that key. It is deferred. `ToLookup` does the same, but runs at once and stores the result. You can then read it many times by key, like a dictionary.

<details>
<summary>Deeper answer</summary>

```csharp
var byStatus = orders.GroupBy(o => o.Status);
foreach (var group in byStatus)
    Console.WriteLine($"{group.Key}: {group.Count()}"); // for example, Paid: 10, Pending: 3

ILookup<string, Order> lookup = orders.ToLookup(o => o.Status);
var paid = lookup["Paid"];        // all paid orders
var none = lookup["Unknown"];     // empty, not an exception (a Dictionary would throw)
```

With EF Core, a `GroupBy` followed by a `Select` of keys and totals (`Count`, `Sum`, `Max`) becomes SQL `GROUP BY`. Returning whole groups of entities is not supported in older EF Core versions and can fail to translate. `ToLookup` always runs in memory.

</details>

**Follow-ups:**
- How do you group by two fields? (`GroupBy(o => new { o.City, o.Status })`)
- How do you get the top customer in each city?

**Avoid saying:** "GroupBy returns a Dictionary." It returns `IEnumerable<IGrouping<TKey, TElement>>`.

### Q7. Why does Distinct not remove duplicate objects, and how do you fix it?

**Say this first:** `Distinct` uses the default equality. For a normal class, that compares references, so two objects with the same values still count as different. Fix it with `DistinctBy` in .NET 6 and later, a custom `IEqualityComparer<T>`, or by overriding `Equals` and `GetHashCode`.

<details>
<summary>Deeper answer</summary>

Options:

- .NET 6 and later: `customers.DistinctBy(c => c.Email)`.
- Any version: `customers.GroupBy(c => c.Email).Select(g => g.First())`.
- Pass an `IEqualityComparer<Customer>` to `Distinct`.
- Use a `record` (C# 9) or an anonymous type. Both compare by values: `customers.Select(c => new { c.Name, c.Email }).Distinct()`.

In EF, `Distinct()` becomes SQL `DISTINCT` on the selected columns. So it works on values there.

</details>

**Follow-ups:**
- What is the difference between `Union` and `Concat`? (`Union` removes duplicates, `Concat` keeps all)

**Avoid saying:** "Distinct compares all properties automatically." It does so only for records, anonymous types and structs. A normal class needs `Equals` and `GetHashCode`.

### Q8. What is the difference between query syntax and method syntax?

**Say this first:** Query syntax looks like SQL: `from o in orders where o.Total > 100 select o`. Method syntax uses method calls: `orders.Where(o => o.Total > 100)`. The compiler turns query syntax into method calls, so both produce the same result.

<details>
<summary>Deeper answer</summary>

Query syntax is easier to read for joins, `let` and many `from` clauses. Method syntax has more operators. `Take`, `Skip`, `Distinct`, `First` and `Count` have no query keyword, so you mix the two styles: `(from o in orders where o.IsPaid select o).Count()`.

Most teams use method syntax for normal work. They use query syntax for joins.

</details>

**Follow-ups:**
- How do you write a left join in LINQ? (`join ... into` plus `DefaultIfEmpty()`, or `LeftJoin` in .NET 10)
- What does `let` do? (stores a value inside the query for later clauses)

**Avoid saying:** "Query syntax is faster because it is like SQL." They compile to the same calls.

### Q9. What is the difference between OrderBy twice and OrderBy then ThenBy?

**Say this first:** A second `OrderBy` sorts the whole list again and throws away the first order. To sort by a second key, use `ThenBy` or `ThenByDescending`. For example, sort by city, then by name inside each city.

<details>
<summary>Deeper answer</summary>

```csharp
var wrong = people.OrderBy(p => p.City).OrderBy(p => p.Name);  // ends up sorted by Name only
var right = people.OrderBy(p => p.City).ThenBy(p => p.Name);   // City, then Name inside each city
```

LINQ's `OrderBy` is a **stable sort**. A stable sort keeps the original order of items with equal keys. `List<T>.Sort()` is not stable. In EF, the whole chain becomes `ORDER BY City, Name`.

</details>

**Follow-ups:**
- Is `List<T>.Sort` stable? (no)
- How do you sort case-insensitively? (pass `StringComparer.OrdinalIgnoreCase` as the comparer)

**Avoid saying:** "OrderBy twice sorts by both keys." It sorts by the last one.

### Q10. How do you page results with Skip and Take?

**Say this first:** I sort first, then skip the earlier pages and take one page. For page 3 with 20 rows, that is `Skip(40).Take(20)`. In EF this becomes `OFFSET` and `FETCH` in SQL Server.

<details>
<summary>Deeper answer</summary>

```csharp
int page = 3, size = 20;
var rows = await db.Orders
    .OrderBy(o => o.CreatedOn).ThenBy(o => o.Id)   // a unique order, so pages do not overlap
    .Skip((page - 1) * size)
    .Take(size)
    .ToListAsync();
```

- Without `OrderBy`, SQL Server may return rows in any order, so pages can repeat or miss rows.
- Call `Take` before `ToList`, or every row is loaded first.
- Also limit the page size on the server, so a caller cannot ask for one million rows.
- Very deep pages are slow, because SQL Server still reads the skipped rows. **Keyset paging** avoids this: `Where(o => o.Id > lastId).Take(size)`.

</details>

**Follow-ups:**
- How do you return the total count? (run a second `CountAsync` query)
- When would you use keyset paging instead of `Skip`?

**Avoid saying:** "I load all rows and page them in Angular." That does not scale.

## Mistakes in real projects

1. **Running a query many times by accident.** For example, `Count()` and then `foreach` on the same EF query. Fix: call `ToList()` once and reuse the list.
2. **Calling `ToList()` too early on an EF query.** Then `Where` and `Take` run in memory on every row. Fix: filter, sort and page first, and call `ToList()` last.
3. **`First` where nothing may match.** `InvalidOperationException` in production. Fix: use `FirstOrDefault` and handle `null`.
4. **Using `Count() > 0` to check existence.** It counts everything. Fix: use `Any()`.
5. **Returning a deferred query from a method that disposes the `DbContext`.** The caller's loop fails. Fix: return a list.

## Compare with

| | Deferred operators | Immediate operators |
| --- | --- | --- |
| Return type | `IEnumerable<T>` or `IQueryable<T>` | A value, one item, or a list or dictionary |
| Examples | `Where`, `Select`, `OrderBy`, `GroupBy`, `Take` | `ToList`, `Count`, `First`, `Any`, `Sum`, `ToLookup` |
| When the work happens | When you loop or call an immediate operator | At once |
| Sees later changes to the source | Yes | No, the result is fixed |
| Runs again if used twice | Yes | No |

For hands-on practice, see [LINQ coding questions](linq-coding-questions.md). For how `IQueryable` turns a query into SQL, see [IEnumerable vs IEnumerator vs IQueryable](ienumerable-vs-ienumerator-vs-iqueryable-and-yield-return.md).

## Where I used this

- Which LINQ query in your project was the hardest? Was it a `GroupBy`, a join or a report?
- Did you ever see an EF query run more than once because of deferred execution? How did you find it?
- Did you replace `First` with `FirstOrDefault`, or `Count() > 0` with `Any()`, after a bug or a slow page?
- On .NET 6 or later, did `DistinctBy`, `MaxBy` or `Chunk` replace older code?

## Remember this

- A LINQ query is a recipe. It runs on `ToList`, `First`, `Count`, `Any` or `foreach`, and runs again each time.
- Returns a sequence = deferred. Returns a value or a list = immediate.
- `First` throws on empty. `Single` throws on 0 or more than 1. The `OrDefault` versions return default on empty.
- `Any()` beats `Count() > 0`. `ThenBy` after `OrderBy`, never `OrderBy` twice.
- `Select` = one to one. `SelectMany` = flatten. `Distinct` on classes needs equality or `DistinctBy`.
