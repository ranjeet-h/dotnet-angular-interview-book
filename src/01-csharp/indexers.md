# Indexers

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You write a `ShiftRoster` class that holds the names of staff for each day of the week. To read Monday's name, other code must call `roster.GetName(0)`. To change it, they call `roster.SetName(0, "Asha")`. This works, but it reads badly.

With an array or a `List<T>`, you write `list[0]`. You want your own class to feel the same: `roster[0]` or `roster["Monday"]`. An indexer gives your class that square-bracket syntax.

## The idea in plain words

Think of the lockers at a railway station cloak room. You do not search the room yourself. You give the attendant a locker number, and the attendant hands you the bag. Behind the counter, the attendant can keep the bags in any order.

- The locker number is the indexer parameter.
- The attendant is the `get` and `set` code of the indexer.
- How the bags are stored inside is hidden from you.

An **indexer** is a special member that lets code use an object like an array, with `obj[key]`. It has a `get` accessor to read and a `set` accessor to write, like a property. An **accessor** is the block of code that runs when you read or write.

## How it works

1. You declare an indexer with the keyword `this` and a parameter list in square brackets: `public string this[int index]`.
2. When code writes `roster[2]`, the compiler calls the `get` accessor with `index = 2`.
3. When code writes `roster[2] = "Ravi"`, the compiler calls the `set` accessor. The new value comes in a hidden variable named `value`.
4. You can have more than one indexer in one class, if their parameter lists differ. This is **overloading**. For example, one takes an `int` and one takes a `string`.
5. The parameter can be any type, and you can have more than one parameter: `this[int row, int column]`.
6. In the compiled code, an indexer is a property named `Item`, with methods `get_Item` and `set_Item`. That is why other .NET languages see it as `Item`.

```mermaid
flowchart LR
    A["roster[2]"] -->|read| G["get accessor runs with index = 2"]
    B["roster[2] = 'Ravi'"] -->|write| S["set accessor runs with index = 2, value = 'Ravi'"]
    G --> D[(private array)]
    S --> D
```

## Code you would write at work

A simple indexer with a range check. This works in every C# version:

```csharp
public class ShiftRoster
{
    private readonly string[] _names = new string[7];

    public string this[int day]
    {
        get
        {
            // Check first, so the caller gets a clear error, not a random one
            if (day < 0 || day > 6) throw new ArgumentOutOfRangeException(nameof(day));
            return _names[day];
        }
        set
        {
            if (day < 0 || day > 6) throw new ArgumentOutOfRangeException(nameof(day));
            _names[day] = value; // "value" is what the caller assigned
        }
    }
}

// Use
var roster = new ShiftRoster();
roster[0] = "Asha";
Console.WriteLine(roster[0]); // Asha
```

An overloaded indexer that takes a string key. It reads like a dictionary:

```csharp
public class AppSettings
{
    private readonly Dictionary<string, string> _values =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase); // "Timeout" and "timeout" are the same key

    // Read-only indexer: no set, so callers cannot change settings
    public string this[string key] =>
        _values.TryGetValue(key, out var v) ? v : null; // return null, not an exception, for a missing key

    public void Load(string key, string value) => _values[key] = value;
}
```

A two-parameter indexer, like a grid of seats in a theatre:

```csharp
public class SeatMap
{
    private readonly bool[,] _booked = new bool[10, 20];

    public bool this[int row, int seat]
    {
        get => _booked[row, seat];
        set => _booked[row, seat] = value; // expression-bodied accessors, C# 7 and later
    }
}

// seatMap[3, 5] = true;
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 to 5 (.NET Framework 1.0 to 4.5) | Indexers with full `get { }` and `set { }` blocks. Overloading and many parameters work. | "Indexers have been in C# from the start. The syntax is `this[...]`." |
| C# 6 (VS 2015, works on .NET Framework 4.6.1) | Read-only indexer with `=>` (expression body). **Index initializers**: `new Dictionary<string, int> { ["a"] = 1 }`. | "From C# 6 I can write a get-only indexer in one line, and fill a dictionary with `[key] = value`." |
| C# 7 and 7.3 (default for .NET Framework projects) | `get =>` and `set =>` on separate accessors. An indexer can return by `ref`. | "On .NET Framework 4.x the default C# version is 7.3, so all of this works there." |
| C# 8 (.NET Core 3.0 and later) | `Index` and `Range` types: `list[^1]` means the last item, `array[1..3]` means a slice. | "`^1` means one from the end. It works on arrays, strings, `List<T>` and spans." |
| C# 9 to 14 (.NET 5 to .NET 10) | An indexer can have an `init` accessor. No big changes to indexers themselves. | "The idea is the same. Only small syntax additions." |
| C# 15 (.NET 11) | **Extension indexers**: you can add an indexer to a type you do not own, inside an `extension` block. | "C# 15 can add an indexer to an existing type. Check the docs for your version." |

## Interview questions

### Q1. What is an indexer in C#?

**Say this first:** An indexer lets you use an object with square brackets, like an array. You declare it with `this` and a parameter, for example `public string this[int index]`. It has `get` and `set` accessors, like a property.

<details>
<summary>Deeper answer</summary>

Indexers make a class that wraps a collection easy to use. `List<T>`, `Dictionary<TKey, TValue>` and `string` all use indexers. `myString[0]` gives the first `char`. `myDict["key"]` gives the value for that key. Inside the indexer you can check the range, look up a cache, or read from another source. The caller does not need to know.

</details>

**Follow-ups:**
- Where have you seen indexers in the .NET library?
- Can an indexer be read-only?

**Avoid saying:** "An indexer is a kind of array." It is a member of a class. The data inside can be anything.

### Q2. What is the difference between an indexer and a property?

**Say this first:** A property has a name and you access it with a dot, like `order.Total`. An indexer has no name and you access it with brackets and a parameter, like `orders[0]`. A property can be static. An indexer cannot be static.

<details>
<summary>Deeper answer</summary>

| | Property | Indexer |
| --- | --- | --- |
| How you call it | `obj.Name` | `obj[key]` |
| Identified by | its name | its parameter list (its signature) |
| Parameters | none | one or more |
| Static allowed | yes | no, instance only |
| Overloading | no | yes, by parameter types |

Both compile to `get` and `set` methods. An indexer compiles to a property named `Item`.

</details>

**Follow-ups:**
- Can you change the name `Item`? (Yes, with the `[IndexerName("...")]` attribute.)
- Can an interface declare an indexer? (Yes.)

**Avoid saying:** "An indexer is a property with a different name." It has no name, and it takes parameters.

### Q3. Can you overload an indexer?

**Say this first:** Yes. A class can have many indexers, as long as each has a different parameter list. For example, `this[int id]` and `this[string code]` can live in the same class.

<details>
<summary>Deeper answer</summary>

```csharp
public class ProductCatalog
{
    private readonly List<Product> _items = new List<Product>();

    public Product this[int id] => _items.FirstOrDefault(p => p.Id == id);
    public Product this[string sku] => _items.FirstOrDefault(p => p.Sku == sku);
}
```

Overloading only by return type is not allowed. The parameter types must differ.

</details>

**Follow-ups:**
- Can an indexer have two parameters?
- What happens if both indexers could match a call?

**Avoid saying:** "You can only have one indexer per class."

### Q4. Can an indexer be static?

**Say this first:** No. In C#, an indexer always belongs to an instance. You need an object to use `obj[...]`. If you need a lookup without an object, use a static method or a static dictionary.

<details>
<summary>Deeper answer</summary>

The compiler gives an error if you write `static` on an indexer. A common alternative is a static class with a method: `CountryCodes.Get("IN")`. Or keep a static `IReadOnlyDictionary<string, string>` and index into that.

</details>

**Follow-ups:**
- Can an indexer be virtual or abstract? (Yes, like a property.)
- Can a struct have an indexer? (Yes.)

**Avoid saying:** "Yes, like a static property." Static properties exist, static indexers do not.

### Q5. What happens when you read a key that is not there, with a dictionary indexer?

**Say this first:** The `Dictionary` indexer throws `KeyNotFoundException` when you read a missing key. Writing to a missing key adds it. So for reading, I use `TryGetValue` when the key may be missing.

<details>
<summary>Deeper answer</summary>

```csharp
var stock = new Dictionary<string, int>();
stock["pen"] = 10;        // adds the key
stock["pen"] = 12;        // overwrites, no error
var x = stock["pencil"];  // throws KeyNotFoundException

if (stock.TryGetValue("pencil", out var qty)) { /* found */ } // safe read
```

`stock.Add("pen", 5)` throws `ArgumentException` if the key exists. The indexer set does not. A `List<T>` indexer throws `ArgumentOutOfRangeException` for a bad index. An array throws `IndexOutOfRangeException`.

</details>

**Follow-ups:**
- What is the difference between `dict.Add(k, v)` and `dict[k] = v`?
- How do you make keys case-insensitive? (Pass `StringComparer.OrdinalIgnoreCase` to the constructor.)

**Avoid saying:** "It returns null." A `Dictionary` throws. Some other types, like `NameValueCollection`, return null.

### Q6. What do `^1` and `1..3` mean inside square brackets?

**Say this first:** These come from C# 8. `^1` is an `Index` that means "one from the end", so `items[^1]` is the last item. `1..3` is a `Range` that means "from index 1 up to, but not including, index 3".

<details>
<summary>Deeper answer</summary>

```csharp
int[] marks = { 40, 55, 70, 85, 90 };
var last = marks[^1];     // 90
var middle = marks[1..3]; // { 55, 70 } - a new array
var firstTwo = marks[..2];// { 40, 55 }
```

Your own class gets `^` support for free if it has a `Count` or `Length` property and an `int` indexer. For ranges, it also needs a `Slice(int start, int length)` method. These need .NET Core 3.0 or later. They are not part of .NET Framework 4.x.

</details>

**Follow-ups:**
- Is `marks[^0]` valid? (It compiles, but it throws at run time, because it points past the end.)
- Does a range on an array copy the data? (Yes. On a `Span<T>` it does not copy.)

**Avoid saying:** "`^1` is a bitwise XOR." Inside brackets on an index, `^` means "from the end".

## Mistakes in real projects

1. **No range check.** The indexer passes a bad index to the inner array, and the caller gets a confusing error. Fix: check the argument and throw `ArgumentOutOfRangeException` with the parameter name.
2. **Heavy work inside the getter.** An indexer that calls the database looks cheap, so people call it in a loop. Fix: keep indexers fast. Use a method like `GetCustomerAsync(id)` for slow work.
3. **Reading a dictionary with the indexer when the key may be missing.** This throws `KeyNotFoundException` in production. Fix: use `TryGetValue`, or `GetValueOrDefault` on .NET Core 2.0 and later.
4. **A public setter on a collection that should not change.** Any code can overwrite items. Fix: make the indexer get-only, or return an `IReadOnlyList<T>`.

## Compare with

| | Indexer | Property | Method like `GetItem(i)` |
| --- | --- | --- | --- |
| Syntax | `obj[i]` | `obj.Name` | `obj.GetItem(i)` |
| Takes parameters | yes | no | yes |
| Can be async | no | no | yes |
| Can be static | no | yes | yes |
| Best for | fast lookups into a collection-like class | one value of the object | slow work, or work with side effects |

Related pages: [Extension methods](extension-methods.md) and [Collections: List, Dictionary, HashSet](collections-list-dictionary-hashset.md).

## Where I used this

- Did you wrap a list or dictionary in your own class, for example a cart or a settings store? Did you add an indexer?
- Have you used `Session["key"]`, `ViewData["key"]` or `Request.QueryString["id"]` in ASP.NET MVC or WebForms? Those are indexers.
- Did a `KeyNotFoundException` ever reach production? What did you change?
- In .NET Core code, have you used `^1` or ranges to read the last items of a list?

## Remember this

- An indexer is declared with `this[...]` and used like `obj[key]`.
- It has `get` and `set`, can be overloaded, and cannot be static.
- It compiles to a property named `Item`.
- `Dictionary` indexer: read of a missing key throws; write adds or overwrites.
- C# 8 and later: `^1` is the last item, `1..3` is a slice.
