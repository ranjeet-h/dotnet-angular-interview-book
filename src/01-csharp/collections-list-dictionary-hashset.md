# Collections: List, Dictionary, HashSet

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

An import job reads 50,000 customer rows from a file. For each row, it checks if the email is already in a `List<string>` of known emails. The job takes 20 minutes. The team blames SQL Server, but the database is fine.

The real problem is `List.Contains`. It checks every item, one by one, for every row. A `HashSet<string>` does the same check almost at once. The job now takes a few seconds.

Picking the right collection is a daily decision. Interviewers ask about it at every level, because a wrong choice is slow or buggy.

## The idea in plain words

Think of three ways to keep things in an office.

- A **register book** with numbered lines is a `List<T>`. Line 5 is easy to open. Finding "Ravi" means reading line by line.
- A **post office with PIN codes** is a `Dictionary<TKey, TValue>`. The PIN code (the key) takes you straight to one box (the value).
- A **guest list at a society gate** is a `HashSet<T>`. The guard only asks, "Is this name on the list?" Each name is on the list once.

A **collection** is an object that holds a group of items. `List<T>`, `Dictionary<TKey, TValue>` and `HashSet<T>` live in the `System.Collections.Generic` namespace. The `<T>` means they are **generic**: you choose the item type, and the compiler checks it.

## How it works

**List&lt;T&gt;** keeps items in an array inside it.

1. When you add an item, the list puts it in the next free slot of its array.
2. When the array is full, the list makes a new array of double the size. Then it copies the old items across.
3. **Capacity** is the size of the inside array. **Count** is how many items you really added.
4. Reading `list[5]` is instant, because an array can jump to any slot.
5. `Contains`, `IndexOf` and `Remove(item)` read items one by one. So they get slower as the list grows.

**Dictionary&lt;TKey, TValue&gt;** is a **hash table**. A hash table stores each item in a slot chosen from a number made from the key.

1. When you add a key, the dictionary calls `key.GetHashCode()`. This returns a number called the **hash code**.
2. It turns the hash code into a **bucket** number. A bucket is one slot in its inside array.
3. Two different keys can land in the same bucket. This is called a **collision**. The dictionary keeps such keys in a small chain.
4. To find a key, it goes to the bucket and calls `Equals` on each key in that chain.
5. So lookup is about the same speed for 10 items or 10 lakh items.

**HashSet&lt;T&gt;** works like a dictionary with keys and no values. It answers "is this here?" fast, and it never stores the same item twice.

```mermaid
flowchart LR
    K["Key: 'IN-560001'"] --> H[GetHashCode]
    H --> B[Bucket number]
    B --> C{Equals on each key in this bucket}
    C -->|match| V[Return value]
    C -->|no match| N[Key not found]
```

Speed of common actions. "O(1)" means the time stays the same as data grows. "O(n)" means time grows with the number of items.

| Action | List&lt;T&gt; | Dictionary&lt;TKey, TValue&gt; | HashSet&lt;T&gt; |
| --- | --- | --- | --- |
| Add at the end | O(1) on average | O(1) on average | O(1) on average |
| Get by index | O(1) | not available | not available |
| Find by key or value | O(n) | O(1) by key | O(1) |
| Insert or remove in the middle | O(n) | O(1) by key | O(1) |
| Keeps insertion order | Yes | Not promised | Not promised |
| Allows duplicates | Yes | No duplicate keys | No |

## Code you would write at work

**List&lt;T&gt;** for an ordered list you show or loop over. Works on .NET Framework 4.x and every later version:

```csharp
var orders = new List<Order>(capacity: 1000); // set capacity when you know the size; fewer copies

orders.Add(new Order { Id = 1, Total = 250m });
orders.AddRange(LoadTodayOrders());

Order first = orders[0];                              // instant: array index
bool hasBig = orders.Exists(o => o.Total > 10000m);   // reads items one by one
orders.RemoveAll(o => o.IsCancelled);                 // safe way to remove many items
orders.Sort((a, b) => a.Total.CompareTo(b.Total));    // sorts in place
```

**Dictionary&lt;TKey, TValue&gt;** for lookups by an ID or a code:

```csharp
// Build once, look up many times. Ignore case so "MH" and "mh" are the same key.
var stateNames = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
{
    ["MH"] = "Maharashtra",
    ["KA"] = "Karnataka"
};

// TryGetValue does one lookup. ContainsKey plus the indexer does two.
if (stateNames.TryGetValue(code, out var name))
{
    Console.WriteLine(name);
}

stateNames["TN"] = "Tamil Nadu";   // indexer set: adds, or replaces if the key exists
// stateNames.Add("MH", "x");       // Add throws ArgumentException for a duplicate key
```

**Group rows into a dictionary of lists.** This is a very common task:

```csharp
var ordersByCustomer = new Dictionary<int, List<Order>>();
foreach (var order in orders)
{
    if (!ordersByCustomer.TryGetValue(order.CustomerId, out var list))
    {
        list = new List<Order>();
        ordersByCustomer[order.CustomerId] = list; // add the empty list once
    }
    list.Add(order);
}
```

**HashSet&lt;T&gt;** for "have I seen this?" checks:

```csharp
var knownEmails = new HashSet<string>(existingEmails, StringComparer.OrdinalIgnoreCase);

foreach (var row in importRows)
{
    // Add returns false if the item is already there, so one call does check and add.
    if (!knownEmails.Add(row.Email))
    {
        duplicates.Add(row);
    }
}

// Set operations change the set in place.
var activeIds = new HashSet<int>(activeCustomerIds);
activeIds.IntersectWith(paidCustomerIds); // keeps only IDs that are in both
```

**Custom keys need Equals and GetHashCode.** A `record` writes both for you (C# 9, .NET 5 and later):

```csharp
public record CityKey(string State, string City); // value equality built in

var population = new Dictionary<CityKey, int>
{
    [new CityKey("MH", "Pune")] = 7_000_000
};
bool found = population.ContainsKey(new CityKey("MH", "Pune")); // true: same values, same key
```

On .NET Framework 4.6.1 you have no records. You override `Equals` and `GetHashCode` in a class yourself, or you use a tuple key such as `(string, string)` with C# 7.

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 2.0 to 4.8 | `List<T>` and `Dictionary<TKey, TValue>` since 2.0. `HashSet<T>` since 3.5. No `TryAdd`, no `GetValueOrDefault`. Default C# version on 4.x projects is 7.3. | "On our 4.6.1 project we used `TryGetValue` and `ContainsKey`. `TryAdd` is not there." |
| .NET Core 2.0 and later | `Dictionary.TryAdd`, `Remove(key, out value)` and the `GetValueOrDefault` extension method appear. | "In Core I use `TryAdd` to add only when the key is new." |
| .NET Core 3.0 and later | You may call `Remove` and `Clear` on a `Dictionary` inside `foreach` on it. Other changes during `foreach` still throw. In .NET Framework, any change throws. | "Removing from a dictionary in a loop is allowed from Core 3.0, but I still prefer collecting keys first." |
| .NET 6 and later | `CollectionsMarshal.GetValueRefOrAddDefault` lets you update a value with one lookup. `List.EnsureCapacity` is added. | "For hot code, `CollectionsMarshal` avoids a second lookup. Normal code does not need it." |
| .NET 8 (C# 12) and later | Collection expressions: `List<int> ids = [1, 2, 3];`. `FrozenDictionary` and `FrozenSet` for read-only lookup data. | "C# 12 collection expressions make setup code shorter." |
| .NET 9 and later | A generic `OrderedDictionary<TKey, TValue>` keeps insertion order. | "If I need a dictionary that keeps order, .NET 9 has a generic `OrderedDictionary`." |

## Interview questions

### Q1. What is the difference between an array and a List&lt;T&gt;?

**Say this first:** An array has a fixed size that you set when you create it. A `List<T>` grows by itself when you add items. Inside, a list uses an array and makes a bigger one when it is full.

<details>
<summary>Deeper answer</summary>

When the inside array is full, the list creates a new array of double the size and copies the items. So most `Add` calls are fast, and a few are slow. On average, `Add` is O(1). If you know the size, pass it as the capacity: `new List<Order>(1000)`. Then no copy is needed.

Arrays are a little faster and use a little less memory. Use arrays for fixed data or very hot code. Use `List<T>` for normal app code, because it has `Add`, `Remove`, `Find` and other helpers.

</details>

**Follow-ups:**
- What is the difference between Capacity and Count?
- What does `TrimExcess` do? (shrinks the inside array to fit the items)

**Avoid saying:** "A list is a linked list in C#." `List<T>` is backed by an array. `LinkedList<T>` is a different class.

### Q2. How does a Dictionary work inside?

**Say this first:** A dictionary is a hash table. It calls `GetHashCode` on the key to pick a bucket. Then it calls `Equals` to find the exact key in that bucket. So lookup by key is O(1) on average.

<details>
<summary>Deeper answer</summary>

Two keys can share a bucket. This is a collision. The dictionary keeps colliding keys in a chain and checks each one with `Equals`. If many keys collide, lookup gets slow, up to O(n) in the worst case.

When the dictionary gets full, it grows its inside arrays and puts every key in a new bucket. This is called **rehashing**. You can avoid it by passing a capacity to the constructor.

The order you get in `foreach` is not promised. It often looks like insertion order, but removals can change it. Do not depend on it.

</details>

**Follow-ups:**
- What happens if two keys have the same hash code?
- Why is the order of a dictionary not guaranteed?

**Avoid saying:** "Dictionary sorts the keys." It does not. `SortedDictionary` does.

### Q3. Why must you override GetHashCode when you override Equals?

**Say this first:** A dictionary and a hash set first use `GetHashCode` to find the bucket. If two equal objects give different hash codes, they go to different buckets. Then the lookup fails, even though `Equals` says they are equal.

<details>
<summary>Deeper answer</summary>

The rule is: if `a.Equals(b)` is true, then `a.GetHashCode()` must equal `b.GetHashCode()`. The opposite is not needed. Two different objects may share a hash code.

```csharp
public sealed class Pin
{
    public string Code { get; }
    public Pin(string code) => Code = code;

    public override bool Equals(object obj) => obj is Pin other && other.Code == Code;
    public override int GetHashCode() => Code.GetHashCode(); // same fields as Equals
}
```

On .NET Core 2.1 and later, use `HashCode.Combine(a, b)` for several fields. A `record` does all of this for you.

</details>

**Follow-ups:**
- What happens if you change a key object after you add it to a dictionary?
- How does a record handle equality?

**Avoid saying:** "GetHashCode must be unique for each object." It does not need to be unique. It must be the same for equal objects.

### Q4. What is the difference between TryGetValue and ContainsKey followed by the indexer?

**Say this first:** `TryGetValue` finds the key once and gives you the value. `ContainsKey` and then `dict[key]` find the key twice. So `TryGetValue` is faster and is the normal choice.

<details>
<summary>Deeper answer</summary>

Reading `dict[key]` for a missing key throws `KeyNotFoundException`. `TryGetValue` returns `false` instead, so you avoid an exception. In multi-threaded code, `ContainsKey` and the indexer also leave a gap between two calls. Another thread can remove the key in that gap. (A normal `Dictionary` should not be shared across threads anyway. Use `ConcurrentDictionary` for that.)

</details>

**Follow-ups:**
- What does the indexer do when you set a key that already exists? (it replaces the value)
- What does `Add` do for a duplicate key? (throws `ArgumentException`)

**Avoid saying:** "The indexer returns null when the key is missing." That is how the old `Hashtable` works. `Dictionary` throws.

### Q5. When would you use a HashSet instead of a List?

**Say this first:** I use a `HashSet<T>` when I need fast "does this exist?" checks, or when I need unique items. `Contains` on a list is O(n). On a hash set it is O(1).

<details>
<summary>Deeper answer</summary>

Use cases: removing duplicates, checking which IDs are already processed, and set maths. Set maths means union, intersection and difference. `HashSet<T>` has `UnionWith`, `IntersectWith`, `ExceptWith`, `IsSubsetOf` and `Overlaps`.

A hash set has no index and does not keep order. If you need to show items in order, keep a list as well, or sort when you read.

`Add` returns `false` when the item is already there. So one call checks and adds.

</details>

**Follow-ups:**
- How do you remove duplicates from a `List<int>`? (`new HashSet<int>(list)` or `list.Distinct().ToList()`)
- How do you make a case-insensitive `HashSet<string>`?

**Avoid saying:** "HashSet keeps items sorted." Use `SortedSet<T>` for that.

### Q6. Can you change a List or Dictionary while you loop over it with foreach?

**Say this first:** No. Adding or removing items inside `foreach` throws `InvalidOperationException`, "Collection was modified". The fix is to loop over a copy, use a `for` loop backwards, or use `RemoveAll`.

<details>
<summary>Deeper answer</summary>

Each collection keeps a version number. Every change bumps it. The enumerator checks the number on each step and throws when it changed.

```csharp
// Wrong: throws InvalidOperationException
// foreach (var o in orders) if (o.IsCancelled) orders.Remove(o);

orders.RemoveAll(o => o.IsCancelled);            // best for List<T>

foreach (var key in cache.Keys.ToList())         // ToList makes a copy to loop over
{
    if (IsExpired(key)) cache.Remove(key);
}
```

From .NET Core 3.0, `Dictionary` allows `Remove` and `Clear` during `foreach`. .NET Framework 4.x does not. So on 4.6.1, always loop over a copy of the keys.

</details>

**Follow-ups:**
- Why does a backward `for` loop work for removing items?
- Is it safe to change a value (not the key) during `foreach`? (setting `dict[key]` still counts as a change on .NET Framework)

**Avoid saying:** "Just use a try-catch around the loop." That hides the bug.

### Q7. Are List and Dictionary thread-safe?

**Say this first:** No. Many threads may read at the same time, if nobody writes. If any thread writes, you must use a `lock` or a concurrent collection like `ConcurrentDictionary`.

<details>
<summary>Deeper answer</summary>

Two threads writing to a `Dictionary` at once can corrupt its inside arrays. On old .NET Framework versions, this could even cause an endless loop with 100% CPU. A common real bug is a `static Dictionary` used as a cache in a web app. Every request is a different thread, so the cache breaks under load. Use `ConcurrentDictionary`, or `MemoryCache` for real caching.

</details>

**Follow-ups:**
- What is the difference between `ConcurrentDictionary` and a `Dictionary` with a lock?
- How do you make a read-only list for callers?

**Avoid saying:** "Reads and writes are fine because .NET handles it." It does not.

### Q8. How do you make a Dictionary with case-insensitive string keys?

**Say this first:** Pass a comparer to the constructor: `new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase)`. Then "Pune" and "PUNE" are the same key.

<details>
<summary>Deeper answer</summary>

The comparer decides both the hash code and equality. `OrdinalIgnoreCase` is fast and does not depend on the user's culture. Use it for codes, IDs and file names. Avoid calling `ToLower()` on every key. It makes extra strings and can give wrong results in some cultures, such as Turkish.

The same works for `HashSet<string>`: `new HashSet<string>(StringComparer.OrdinalIgnoreCase)`.

</details>

**Follow-ups:**
- What is the difference between `Ordinal` and `InvariantCulture` comparison?

**Avoid saying:** "Call ToUpper on every key." It works, but it is slower and easy to forget in one place.

## Mistakes in real projects

1. **`List.Contains` inside a loop.** This turns O(n) into O(n × m) and makes imports slow. Fix: put the items in a `HashSet<T>` or a `Dictionary` first.
2. **Reading `dict[key]` for a key that may be missing.** This throws `KeyNotFoundException` in production. Fix: use `TryGetValue`.
3. **A custom class as a key without `Equals` and `GetHashCode`.** The lookup compares references, so it never finds a new object with the same values. Fix: override both, or use a record or a tuple.
4. **Changing a key's fields after adding it.** The key now sits in the wrong bucket and cannot be found. Fix: make keys immutable, meaning they cannot change.
5. **A `static Dictionary` shared by all web requests.** It breaks under load. Fix: use `ConcurrentDictionary` or `MemoryCache`.

## Compare with

| | List&lt;T&gt; | Dictionary&lt;TKey, TValue&gt; | HashSet&lt;T&gt; |
| --- | --- | --- | --- |
| Holds | Items in order | Key and value pairs | Unique items |
| Fast at | Index access, adding at the end | Lookup by key | "Is this here?" checks |
| Slow at | Searching, removing in the middle | Nothing common | Nothing common; no index |
| Duplicates | Allowed | Keys unique | Not allowed |
| Typical use | Rows to show on screen | ID to object lookup, grouping | Removing duplicates, seen IDs |

## Where I used this

- Did you ever speed up a loop by switching from `List.Contains` to a `HashSet` or `Dictionary`? How big was the gain?
- Which dictionary did you build to cache lookup data, like states, products or settings?
- Did you hit a `KeyNotFoundException` or "Collection was modified" error in production? What was the fix?
- Did you use a custom class or a tuple as a dictionary key? How did you handle equality?

## Remember this

- `List<T>` = array inside, grows by doubling, fast index, slow search.
- `Dictionary` and `HashSet` = hash table, O(1) lookup, order not promised.
- Override `Equals` and `GetHashCode` together. Equal objects need equal hash codes.
- Use `TryGetValue`. Do not change a collection inside `foreach` on it.
- None of these are thread-safe for writes. Use `lock` or `ConcurrentDictionary`.
