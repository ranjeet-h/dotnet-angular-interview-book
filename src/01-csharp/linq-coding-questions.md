# LINQ coding questions

> Type: B · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

In many Indian interviews for .NET roles, the interviewer shares a small list of employees or orders. Then they ask you to write a LINQ query on a shared screen or in Notepad. This page has the five problems that come up most often.

All problems use these sample classes. On .NET Framework 4.x (C# 7.3), records do not exist. Use a class with public properties instead. The LINQ code is the same.

```csharp
// C# 9 and later. On .NET Framework, write a class with get/set properties instead.
public record Employee(int Id, string Name, string Dept, decimal Salary);
public record Customer(int Id, string Name);
public record Order(int Id, int CustomerId, decimal Amount);

var employees = new List<Employee>
{
    new(1, "Asha",  "IT",    50000),
    new(2, "Ravi",  "IT",    70000),
    new(3, "Meena", "HR",    40000),
    new(4, "Kiran", "Sales", 45000),
    new(5, "Neha",  "IT",    60000),
    new(6, "Amit",  "Sales", 55000),
};
```

## Problem 1: Count and average salary per department

Show each department with its number of employees and its average salary. Put the biggest department first.

## What the interviewer is checking

- Do you know `GroupBy`, and what a group looks like?
- Can you use `Count` and `Average` on a group?
- Can you sort by more than one key with `ThenBy`?

## Think before you code

1. Put employees into groups by `Dept`. Each group has a `Key` (the department name) and the employees in it.
2. For each group, make a new object with the key, the count and the average.
3. Sort by count, biggest first. If two counts are equal, sort by name so the output is stable.

## Solution

```csharp
// Method syntax. This is what most teams write.
var report = employees
    .GroupBy(e => e.Dept)
    .Select(g => new
    {
        Dept = g.Key,
        Count = g.Count(),
        AverageSalary = g.Average(e => e.Salary)
    })
    .OrderByDescending(x => x.Count)
    .ThenBy(x => x.Dept);       // tie-breaker keeps the order predictable

foreach (var row in report)
    Console.WriteLine($"{row.Dept}: {row.Count}, {row.AverageSalary}");
```

The same query in query syntax. Some interviewers ask for both:

```csharp
var report2 =
    from e in employees
    group e by e.Dept into g
    orderby g.Count() descending, g.Key
    select new { Dept = g.Key, Count = g.Count(), AverageSalary = g.Average(x => x.Salary) };
```

Time cost: O(n) to group, plus O(d log d) to sort the d departments. Space cost: O(n), because the groups hold every employee.

## Dry run

| Step | What happens |
| --- | --- |
| GroupBy | IT: Asha, Ravi, Neha. HR: Meena. Sales: Kiran, Amit. |
| Select | IT: 3, 60000. HR: 1, 40000. Sales: 2, 50000. |
| OrderByDescending(Count) | IT (3), Sales (2), HR (1). |

Output:

```text
IT: 3, 60000
Sales: 2, 50000
HR: 1, 40000
```

## Edge cases

- **Empty list.** The result is empty. No error, because `Average` never runs on an empty group.
- **Null department.** `GroupBy` accepts a null key. You get one group with `Key == null`. Show it as "No department" if needed.
- **"IT" and "it".** These become two groups. Pass a comparer: `GroupBy(e => e.Dept, StringComparer.OrdinalIgnoreCase)`.
- **Empty source with `Average` directly.** `employees.Average(e => e.Salary)` on an empty list throws `InvalidOperationException`. Check with `Any()` first.

## Follow-up versions

- **Highest paid person in each department.** `employees.GroupBy(e => e.Dept).Select(g => g.OrderByDescending(e => e.Salary).First())`. In .NET 6 and later, `g.MaxBy(e => e.Salary)` does the same in one pass.
- **Only departments with more than one person.** Add `.Where(g => g.Count() > 1)` after `GroupBy`. This is like `HAVING` in SQL.
- **Just the counts.** .NET 9 added `CountBy`: `employees.CountBy(e => e.Dept)` gives key and count pairs.
- **Same query with EF Core.** EF Core turns `GroupBy` plus `Count` or `Average` into SQL `GROUP BY`. Select only the key and the totals, or it may fail to translate.

## Remember this

- `GroupBy` gives groups. Each group has a `Key` and its items.
- Use `Count`, `Sum`, `Average`, `Max` on the group inside `Select`.
- `OrderByDescending` then `ThenBy` for a second sort key.
- `Where` after `GroupBy` works like SQL `HAVING`.

## Problem 2: Second highest salary

Find the second highest salary. Then make it work for any N.

## What the interviewer is checking

- Do you remove duplicate salaries first?
- Do you handle "there is no second salary" without a crash?
- Do you know `Skip` and `FirstOrDefault`?

## Think before you code

1. Take only the salaries.
2. Remove duplicates with `Distinct`. If two people earn 70000, 70000 is still only the highest salary.
3. Sort from high to low.
4. Skip N minus 1 salaries and take the next one.
5. Return null when there is no Nth salary. A plain `decimal` would return 0, which looks like a real salary.

## Solution

```csharp
static decimal? NthHighestSalary(IEnumerable<Employee> employees, int n)
{
    if (n < 1) throw new ArgumentOutOfRangeException(nameof(n)); // Skip(-1) would not fail, so check here

    return employees
        .Select(e => (decimal?)e.Salary)   // nullable, so "not found" is null and not 0
        .Distinct()
        .OrderByDescending(s => s)
        .Skip(n - 1)
        .FirstOrDefault();
}

var second = NthHighestSalary(employees, 2); // 60000
```

To get the people who earn that salary, filter by it:

```csharp
var secondEarners = employees.Where(e => e.Salary == second).ToList(); // can be more than one person
```

Time cost: O(n log n) because of the sort. Space cost: O(n) for the distinct salaries.

## Dry run

Add one more employee who earns 70000, so there is a tie.

| Step | Values |
| --- | --- |
| Select | 50000, 70000, 40000, 45000, 60000, 55000, 70000 |
| Distinct | 50000, 70000, 40000, 45000, 60000, 55000 |
| OrderByDescending | 70000, 60000, 55000, 50000, 45000, 40000 |
| Skip(1) | 60000, 55000, 50000, 45000, 40000 |
| FirstOrDefault | 60000 |

Without `Distinct`, the answer would be 70000 again. That is the most common wrong answer.

## Edge cases

- **Only one distinct salary.** `Skip(1)` leaves nothing, so the method returns null.
- **Empty list.** Returns null.
- **N is 0 or negative.** `Skip` treats a negative count as 0, so you would get the highest salary. The guard clause throws instead.
- **Many rows in the database.** Do not load all rows into memory. Write the same chain on the EF `IQueryable` itself, so SQL Server does the sorting.
- **Passing a `DbSet` to this method.** The parameter is `IEnumerable<Employee>`, so every row loads first. Change the parameter to `IQueryable<Employee>` for database use.

## Follow-up versions

- **SQL version.** Interviewers often ask for both. In T-SQL, use `DENSE_RANK() OVER (ORDER BY Salary DESC)` and filter where the rank is 2.
- **Second highest per department.** Group by `Dept`, then run the same `Distinct`, `OrderByDescending`, `Skip(1)` inside each group.
- **Without LINQ.** Loop once and keep two variables, `highest` and `second`. This is O(n) time and O(1) space.

## Remember this

- `Distinct` first, or ties give the wrong answer.
- `Skip(n - 1).FirstOrDefault()` gets the Nth item.
- Cast to `decimal?` so "not found" is null, not 0.
- For big tables, let SQL Server do it with `DENSE_RANK`.

## Problem 3: Find duplicates in a list

Given `int[] numbers = { 4, 2, 7, 2, 9, 4, 4 };`, print each number that appears more than once and how many times it appears.

## What the interviewer is checking

- Can you use `GroupBy` with `Where` on the count?
- Do you know a faster way with `HashSet`?
- Do you know the difference between finding and removing duplicates?

## Think before you code

1. Group the numbers by their own value.
2. Keep only groups with more than one item.
3. Return the value and the count.

## Solution

```csharp
int[] numbers = { 4, 2, 7, 2, 9, 4, 4 };

var duplicates = numbers
    .GroupBy(n => n)
    .Where(g => g.Count() > 1)
    .Select(g => new { Value = g.Key, Times = g.Count() });

foreach (var d in duplicates)
    Console.WriteLine($"{d.Value} appears {d.Times} times");
```

A faster way when you only need the duplicate values, not the counts:

```csharp
var seen = new HashSet<int>();
// HashSet.Add returns false when the value is already there.
var dupValues = numbers.Where(n => !seen.Add(n)).Distinct().ToList(); // ToList runs it once, right now
```

Time cost: O(n) for both. Space cost: O(n). The `HashSet` version does not build groups, so it uses less memory.

## Dry run

| Step | Result |
| --- | --- |
| GroupBy | 4: [4, 4, 4], 2: [2, 2], 7: [7], 9: [9] |
| Where Count > 1 | 4: [4, 4, 4], 2: [2, 2] |
| Select | (4, 3), (2, 2) |

Output:

```text
4 appears 3 times
2 appears 2 times
```

`GroupBy` keeps groups in the order each key first appears. 4 comes before 2 in the input, so 4 prints first.

The `HashSet` version gives `2, 4`. The first value that fails `Add` is the second 2 (index 3), then the second 4 (index 5).

## Edge cases

- **No duplicates.** Both versions return an empty result.
- **Empty array.** Empty result, no error.
- **Null array.** LINQ methods throw `ArgumentNullException`. Check for null first if the input can be null.
- **Strings with different case.** Use `GroupBy(s => s, StringComparer.OrdinalIgnoreCase)`.
- **HashSet version run twice.** `seen` keeps its values. If you do not call `ToList`, the query runs again on each loop and gives a wrong result. Do not put side effects inside a LINQ query you will run more than once.

## Follow-up versions

- **Remove duplicates.** `numbers.Distinct()`. To remove duplicate objects by one property, use `DistinctBy(e => e.Email)` in .NET 6 and later. On older versions, use `GroupBy(e => e.Email).Select(g => g.First())`.
- **Word count in a sentence.** Split the text, then group: `text.Split(' ', StringSplitOptions.RemoveEmptyEntries).GroupBy(w => w.ToLower())`. On .NET Framework, write `text.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries)`, because the single-char overload does not exist there.
- **Top 3 most frequent words.** Add `.OrderByDescending(g => g.Count()).Take(3)`.

## Remember this

- Duplicates: `GroupBy(x => x).Where(g => g.Count() > 1)`.
- `HashSet.Add` returns false for a value it already has.
- `Distinct` removes duplicates. `DistinctBy` (.NET 6+) does it by one property.
- Avoid side effects inside LINQ, because the query can run more than once.

## Problem 4: First non-repeating character

Find the first character in a string that appears only once. For "swiss", the answer is 'w'.

## What the interviewer is checking

- Can you treat a string as a list of characters? (`string` implements `IEnumerable<char>`.)
- Do you know that `GroupBy` keeps the original order?
- Do you return something clear when there is no answer?

## Think before you code

1. Group the characters of the string.
2. Keep groups with count 1.
3. Take the first one. Groups come in the order each character first appears, so this is the first unique character.
4. Return `char?` so "no unique character" can be null.

## Solution

```csharp
static char? FirstUniqueChar(string text)
{
    if (text == null) throw new ArgumentNullException(nameof(text));

    return text
        .GroupBy(c => c)
        .Where(g => g.Count() == 1)
        .Select(g => (char?)g.Key)   // nullable, so "none" is null
        .FirstOrDefault();
}

Console.WriteLine(FirstUniqueChar("swiss"));   // w
Console.WriteLine(FirstUniqueChar("aabb") == null); // True
```

Character count as a dictionary, which is often the next question:

```csharp
Dictionary<char, int> counts = "banana"
    .GroupBy(c => c)
    .ToDictionary(g => g.Key, g => g.Count()); // b=1, a=3, n=2
```

Time cost: O(n). Space cost: O(k), where k is the number of different characters.

## Dry run

Input: "swiss"

| Step | Result |
| --- | --- |
| GroupBy | s: [s, s, s], w: [w], i: [i] |
| Where Count == 1 | w: [w], i: [i] |
| FirstOrDefault | 'w' |

The order is s, w, i because that is the order they first appear. So 'w' comes before 'i'.

## Edge cases

- **Empty string.** Returns null.
- **All characters repeat**, like "aabb". Returns null.
- **Case.** 'S' and 's' are different. Use `char.ToLowerInvariant(c)` in `GroupBy` if they should be the same.
- **Spaces.** A space is a character too. Filter with `Where(c => !char.IsWhiteSpace(c))` if needed.
- **Null input.** The guard clause throws a clear error.

## Follow-up versions

- **Without LINQ.** Loop once to fill a `Dictionary<char, int>`. Loop over the string again and return the first character with count 1. This is also O(n).
- **First repeating character.** Use a `HashSet<char>` and return the first character where `Add` returns false.
- **Are two strings anagrams?** Compare `a.OrderBy(c => c)` with `b.OrderBy(c => c)` using `SequenceEqual`.

## Remember this

- A `string` is an `IEnumerable<char>`, so LINQ works on it.
- `GroupBy` keeps first-appearance order. That is why `FirstOrDefault` works here.
- Return `char?` and say why: "none" should not look like a real character.
- Character count: `GroupBy(c => c).ToDictionary(g => g.Key, g => g.Count())`.

## Problem 5: Total order amount per customer, including customers with no orders

Show each customer with their order count and total amount. Customers with no orders must show 0. Biggest total first.

```csharp
var customers = new List<Customer> { new(1, "Asha"), new(2, "Ravi"), new(3, "Neha") };
var orders = new List<Order> { new(101, 1, 500), new(102, 1, 300), new(103, 3, 200) };
```

## What the interviewer is checking

- Do you know that `Join` is an inner join and drops customers with no orders?
- Can you write a left join with `GroupJoin`, or with `DefaultIfEmpty`?
- Do you know that `Sum` of an empty list is 0?

## Think before you code

1. A plain `Join` would drop Ravi, because Ravi has no orders.
2. `GroupJoin` gives each customer with the list of their orders. That list can be empty.
3. `Count()` and `Sum()` of an empty list are both 0. So Ravi shows 0 without extra code.
4. Sort by total, biggest first.

## Solution

```csharp
var report = customers
    .GroupJoin(
        orders,
        c => c.Id,               // key from the left side
        o => o.CustomerId,       // key from the right side
        (c, custOrders) => new
        {
            c.Name,
            OrderCount = custOrders.Count(),
            Total = custOrders.Sum(o => o.Amount)  // 0 for an empty list
        })
    .OrderByDescending(x => x.Total);
```

The same in query syntax. Interviewers know this shape as the LINQ left join:

```csharp
var report2 =
    from c in customers
    join o in orders on c.Id equals o.CustomerId into custOrders
    select new { c.Name, OrderCount = custOrders.Count(), Total = custOrders.Sum(o => o.Amount) };
```

When you need one row per order instead (a flat left join), add `DefaultIfEmpty`:

```csharp
var flat =
    from c in customers
    join o in orders on c.Id equals o.CustomerId into custOrders
    from o in custOrders.DefaultIfEmpty()      // gives null when there is no order
    select new { c.Name, OrderId = o?.Id, Amount = o?.Amount ?? 0 };
```

Time cost: O(c + o). `GroupJoin` builds a lookup of the orders first, so it does not loop over all orders for each customer. Space cost: O(o) for the lookup.

## Dry run

| Step | Result |
| --- | --- |
| Lookup of orders by CustomerId | 1: [101, 102], 3: [103] |
| Asha (Id 1) | 2 orders, 500 + 300 = 800 |
| Ravi (Id 2) | no orders, count 0, total 0 |
| Neha (Id 3) | 1 order, 200 |
| OrderByDescending(Total) | Asha 800, Neha 200, Ravi 0 |

## Edge cases

- **No orders at all.** Every customer shows 0 and 0.
- **An order for a customer who does not exist.** It does not appear, because the left side is customers.
- **Flat version.** `o` can be null after `DefaultIfEmpty`, so use `o?.Id`. Without the `?`, you get a `NullReferenceException`.
- **EF Core.** EF Core cannot translate every `GroupJoin` shape. The `DefaultIfEmpty` form becomes a SQL `LEFT JOIN`. For totals, navigation properties are safer. Check the SQL it creates with logging.

## Follow-up versions

- **Inner join only.** Use `Join` instead of `GroupJoin`. Ravi disappears.
- **.NET 10.** .NET 10 added a `LeftJoin` method to LINQ, so you can write a left join without `GroupJoin` and `DefaultIfEmpty`. Check the docs for your version before you use it.
- **With navigation properties in EF Core.** If `Customer` has an `Orders` collection, write `customers.Select(c => new { c.Name, Total = c.Orders.Sum(o => o.Amount) })`. EF writes the join for you.
- **SQL version.** `SELECT c.Name, COUNT(o.Id), ISNULL(SUM(o.Amount), 0) FROM Customers c LEFT JOIN Orders o ON o.CustomerId = c.Id GROUP BY c.Id, c.Name;` In SQL, `SUM` of no rows is NULL, so `ISNULL` is needed. LINQ to Objects gives 0.

## Remember this

- `Join` is an inner join. `GroupJoin` keeps every left item.
- Left join: `join ... into g` then `from x in g.DefaultIfEmpty()`.
- After `DefaultIfEmpty`, the right side can be null. Use `?.`.
- In LINQ to Objects, `Sum` of an empty list is 0. In SQL it is NULL.
