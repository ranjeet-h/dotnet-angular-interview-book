# Arrays: single, multi-dimensional and jagged

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A cinema app stores seats for a hall. Every row has 20 seats, so a grid fits well. Another app stores marks for each student, but each student took a different number of tests. A grid wastes space there, and a list of lists fits better.

C# gives you three kinds of arrays for these cases. Interviewers ask about them in the first round. They check that you know the syntax, the difference between `[,]` and `[][]`, and when to pick a `List<T>` instead.

## The idea in plain words

Think of three ways to park cars.

- **Single-dimensional array:** one straight line of parking slots, numbered 0, 1, 2 and so on.
- **Multi-dimensional array:** a parking lot drawn as a perfect grid. Every row has the same number of slots. You find a car by row and column, like `[2, 5]`.
- **Jagged array:** a row of separate garages. Each garage is its own line of slots, and each one can have a different length. You first pick the garage, then the slot, like `[2][5]`.

An **array** is a fixed-size block of items of one type, stored next to each other in memory. You reach each item by its **index**, which is its position number. The first index is 0.

## How it works

1. **You create the array with a size.** `new int[5]` makes room for 5 `int` values. The size cannot change later.
2. **Every item starts with its default value.** Numbers start at 0, `bool` at `false`, and reference types at `null`.
3. **You read and write by index.** `marks[0]` is the first item. `marks[marks.Length - 1]` is the last. A wrong index throws `IndexOutOfRangeException`.
4. **A multi-dimensional array** uses commas: `int[,]` has 2 dimensions, `int[,,]` has 3. It is one block of memory shaped like a grid. Every row has the same length.
5. **A jagged array** is an array of arrays: `int[][]`. The outer array holds references to inner arrays. Each inner array is separate and can have its own length.
6. **Every array is a reference type**, even `int[]`. The variable holds an address. All arrays come from the `System.Array` class, which gives methods like `Sort`, `IndexOf` and `Copy`.

```mermaid
flowchart LR
    subgraph Multi["int[,] grid = new int[2, 3]"]
        G["one block: [0,0] [0,1] [0,2] [1,0] [1,1] [1,2]"]
    end
    subgraph Jagged["int[][] rows = new int[2][]"]
        O["outer array"] --> R0["row 0: int[3]"]
        O --> R1["row 1: int[1]"]
    end
```

## Code you would write at work

The three kinds side by side (any C# version):

```csharp
// Single-dimensional
int[] marks = new int[3];            // { 0, 0, 0 }
int[] scores = { 72, 45, 88 };       // size comes from the values

// Multi-dimensional (rectangular): every row has 4 seats
bool[,] booked = new bool[3, 4];
booked[1, 2] = true;                 // row 1, seat 2
int rows = booked.GetLength(0);      // 3
int seats = booked.GetLength(1);     // 4
int total = booked.Length;           // 12, all cells

// Jagged: each student has a different number of test marks
int[][] studentMarks = new int[3][]; // 3 rows, each one is null for now
studentMarks[0] = new[] { 80, 75 };
studentMarks[1] = new[] { 90 };
studentMarks[2] = new int[0];        // no tests yet, empty but not null
```

Looping over each kind:

```csharp
for (int r = 0; r < booked.GetLength(0); r++)
    for (int c = 0; c < booked.GetLength(1); c++)
        if (!booked[r, c]) Console.WriteLine($"Free: row {r}, seat {c}");

foreach (int[] student in studentMarks)       // outer loop gives each inner array
    Console.WriteLine(student.Length == 0 ? "No marks" : string.Join(", ", student));
```

Modern syntax, from C# 8 and C# 12 (.NET Core 3.0 and .NET 8):

```csharp
int[] ids = [10, 20, 30, 40, 50];   // C# 12 collection expression
int last = ids[^1];                 // C# 8: 50, counting from the end
int[] middle = ids[1..4];           // C# 8: { 20, 30, 40 }, a new copied array
int[][] grid = [[1, 2], [3]];       // C# 12 works for jagged, not for [,] arrays
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| C# 1 (.NET Framework 1.0) | Single, multi-dimensional and jagged arrays. `System.Array` methods like `Sort`, `Reverse`, `IndexOf` and `Copy`. | "Array syntax has not changed since C# 1." |
| C# 3 (.NET Framework 3.5) | `new[] { 1, 2, 3 }` lets the compiler find the item type. LINQ adds `ToArray()`, `Contains` and `SequenceEqual`. | "I often build arrays with LINQ `ToArray()`." |
| .NET Framework 4.6 | `Array.Empty<T>()` gives a shared empty array, so you do not create a new one each time. | "In 4.6.1 I return `Array.Empty<T>()` instead of `new T[0]`." |
| .NET Core 2.0 and later | `Array.Fill` sets every item to one value. It is not in .NET Framework. | "On .NET Framework I fill with a loop." |
| C# 8 (.NET Core 3.0) | Indices `^1` and ranges `1..4`. They need the `Index` and `Range` types, which .NET Framework does not have. | "`ids[^1]` is the last item. A range on an array makes a copy." |
| C# 12 (.NET 8) | Collection expressions: `int[] a = [1, 2, 3];`. The spread `..` joins arrays: `[..first, ..second]`. | "One syntax now creates arrays, lists and spans." |
| .NET 9 and .NET 10 and later | No change to array rules. `Span<T>` is the modern way to work on part of an array without copying. | "For slices without copies, I use `Span<T>` or `AsSpan()`." |

## Interview questions

### Q1. What is the difference between a multi-dimensional array and a jagged array?

**Say this first:** A multi-dimensional array, like `int[,]`, is one rectangular block where every row has the same length. A jagged array, like `int[][]`, is an array of separate arrays, so each row can have a different length. You write `grid[1, 2]` for the first and `rows[1][2]` for the second.

<details>
<summary>Deeper answer</summary>

| | Multi-dimensional `int[,]` | Jagged `int[][]` |
| --- | --- | --- |
| Shape | Rectangle, all rows equal | Each row can differ |
| Memory | One block | Outer array plus one array per row |
| Create | `new int[3, 4]`, all in one step | `new int[3][]`, then create each row |
| Access | `a[1, 2]` | `a[1][2]` |
| Row count | `a.GetLength(0)` | `a.Length` |
| Speed | Usually slower to index | Usually faster, the JIT optimizes 1D arrays well |

Code analysis rule CA1814 says to prefer jagged arrays over multi-dimensional ones. The reasons are speed, and less wasted space when rows differ. I use a multi-dimensional array when the data is truly a fixed grid, like a chess board or a seat map.

</details>

**Follow-ups:**
- What is the default value of each row in `new int[3][]`? (`null`. You must create each row.)
- Can a jagged array hold multi-dimensional arrays? (Yes, like `int[][,]`, but it is rare.)

**Avoid saying:** "Jagged and multi-dimensional are the same, just different syntax." Their memory layout and rules differ.

### Q2. What is the difference between Length, GetLength, Rank and Count?

**Say this first:** `Length` is the total number of items in an array, across all dimensions. `GetLength(n)` is the size of one dimension. `Rank` is the number of dimensions. `Count` is the property on `List<T>` and other collections, not on arrays.

<details>
<summary>Deeper answer</summary>

```csharp
int[,] grid = new int[3, 4];
Console.WriteLine(grid.Length);        // 12
Console.WriteLine(grid.GetLength(0));  // 3 rows
Console.WriteLine(grid.GetLength(1));  // 4 columns
Console.WriteLine(grid.Rank);          // 2

int[][] jagged = new int[3][];
Console.WriteLine(jagged.Length);      // 3, only the outer array
Console.WriteLine(jagged.Rank);        // 1, a jagged array is a 1D array of arrays
```

There is also LINQ's `Count()` method. On an array it works, but `Length` is direct and clearer.

</details>

**Follow-ups:**
- How do you count all items in a jagged array? (`jagged.Sum(r => r.Length)`, if no row is `null`.)
- What does `GetUpperBound(0)` return? (The last valid index of that dimension, so `GetLength(0) - 1`.)

**Avoid saying:** "`Length` of a 2D array is the number of rows." It is the total of all cells.

### Q3. What is the difference between an array, an ArrayList and a `List<T>`?

**Say this first:** An array has a fixed size and one item type. `List<T>` is also typed, but it grows when you add items. `ArrayList` grows too, but it stores `object`, so value types get boxed and you need casts. In new code I use arrays or `List<T>`, never `ArrayList`.

<details>
<summary>Deeper answer</summary>

| | `int[]` | `ArrayList` | `List<int>` |
| --- | --- | --- | --- |
| Size | Fixed | Grows | Grows |
| Type safe | Yes | No, holds `object` | Yes |
| Boxing for `int` | No | Yes | No |
| Since | .NET 1.0 | .NET 1.0 | .NET 2.0 |

`List<T>` uses an array inside. When the array is full, it creates a bigger one, about double the size, and copies the items. If you know the count, pass it to the constructor, like `new List<Order>(500)`, to avoid these copies.

I use arrays for fixed data, like lookup tables or method results that will not change size. I use `List<T>` when I add or remove items.

</details>

**Follow-ups:**
- What is the capacity of a `List<T>`? (The size of the inner array. `Count` is how many items are used.)
- Why is `ArrayList` slow for numbers? (Every add boxes, and every read unboxes.)

**Avoid saying:** "`List<T>` is a linked list." It is backed by an array.

### Q4. Can you change the size of an array?

**Say this first:** No. An array's size is fixed when you create it. `Array.Resize` looks like it resizes, but it creates a new array, copies the items, and points your variable to the new one. If the size changes often, use `List<T>`.

<details>
<summary>Deeper answer</summary>

```csharp
int[] codes = { 1, 2, 3 };
int[] sameArray = codes;
Array.Resize(ref codes, 5);       // codes is now a NEW array: { 1, 2, 3, 0, 0 }
Console.WriteLine(sameArray.Length); // 3, the old array did not change
```

This is why `Resize` needs `ref`. It must replace your variable with the new array. Any other variable still points to the old one. Calling `Resize` in a loop copies the data every time, so it is slow.

</details>

**Follow-ups:**
- How does `List<T>` grow? (It doubles its inner array when full.)
- How do you add an item to the end of an array in C# 12? (`codes = [..codes, 4];`, which still creates a new array.)

**Avoid saying:** "`Array.Resize` grows the array in place." It creates a new array.

### Q5. Are arrays value types or reference types? What happens when you copy one?

**Say this first:** Every array is a reference type, even an array of `int`. Assigning it to another variable copies only the address, so both variables share the same items. To get a separate copy, use `Clone()`, `Array.Copy` or `ToArray()`.

<details>
<summary>Deeper answer</summary>

```csharp
int[] a = { 1, 2, 3 };
int[] b = a;              // same array
b[0] = 99;
Console.WriteLine(a[0]);  // 99

int[] c = (int[])a.Clone(); // a new array with the same values
c[1] = 50;
Console.WriteLine(a[1]);  // 2, a is not changed
```

`Clone()` is a **shallow copy**. It copies the items as they are. For an array of numbers, that is a full copy. For an array of `Customer` objects, it copies the references. Both arrays then point to the same `Customer` objects. A **deep copy** would also copy each `Customer`.

Also, `==` on two arrays compares references. Use `a.SequenceEqual(b)` from LINQ to compare the items.

</details>

**Follow-ups:**
- What does a method see if you pass it an array and it changes `arr[0]`? (The caller sees the change.)
- How do you deep copy an array of objects? (Copy each object, for example with a copy constructor or a mapping method.)

**Avoid saying:** "`int[]` is a value type because `int` is." The array itself is always on the heap.

### Q6. What is array covariance, and why can it throw an exception?

**Say this first:** C# lets you treat a `string[]` as an `object[]`. This is called **array covariance**. But if you then put a non-string into it, you get an `ArrayTypeMismatchException` at run time. The real array is still a `string[]`.

<details>
<summary>Deeper answer</summary>

```csharp
string[] names = { "Asha", "Ravi" };
object[] items = names;    // allowed: covariance
items[0] = 42;             // ArrayTypeMismatchException at run time
```

The runtime checks every write to a reference-type array for this reason. That check costs a little time. Generic collections like `List<T>` are not covariant, so `List<object> x = new List<string>();` does not build. `IEnumerable<object>` is covariant, but it is read-only, so it is safe. The page "Covariance and contravariance" explains this.

</details>

**Follow-ups:**
- Does covariance work for `int[]` to `object[]`? (No. It works only for reference types.)
- Why is `IEnumerable<T>` covariance safe? (You can only read from it.)

**Avoid saying:** "The compiler stops this." It builds fine and fails at run time.

### Q7. What do ^1 and 1..3 mean on an array?

**Say this first:** They are indices and ranges from C# 8. `^1` means the last item, `^2` the second last. `1..3` means items from index 1 up to, but not including, index 3. On an array, a range creates a new array with a copy of those items.

<details>
<summary>Deeper answer</summary>

```csharp
int[] n = [10, 20, 30, 40, 50];
int last = n[^1];        // 50
int[] firstTwo = n[..2]; // { 10, 20 }
int[] fromTwo = n[2..];  // { 30, 40, 50 }
int[] noEnds = n[1..^1]; // { 20, 30, 40 }
```

The start is included and the end is excluded. This matches how `Substring` and `Skip`/`Take` work. These need the `System.Index` and `System.Range` types. They exist from .NET Core 3.0, not in .NET Framework. To slice without a copy, use `n.AsSpan(1, 3)`.

</details>

**Follow-ups:**
- What is `n[^0]`? (It throws. `^0` is one past the last item.)
- Do ranges work on strings? (Yes. `"Hello"[1..3]` gives `"el"`.)

**Avoid saying:** "`n[1..3]` includes index 3." The end is excluded.

## Mistakes in real projects

1. **Forgetting to create the rows of a jagged array.** `new int[3][]` gives three `null` rows, and `rows[0][0] = 1` throws `NullReferenceException`. Fix: create each row with `new int[size]` first.
2. **Returning `null` instead of an empty array.** Every caller must check for `null`. Fix: return `Array.Empty<T>()`, from .NET Framework 4.6 and later.
3. **Using `Array.Resize` in a loop.** Each call copies the whole array. Fix: use `List<T>`, then call `ToArray()` once at the end.
4. **Comparing arrays with `==`.** Two arrays with the same items are not equal by `==`. Fix: use `SequenceEqual`.
5. **Off-by-one errors.** `for (int i = 0; i <= arr.Length; i++)` reads one past the end. Fix: use `<` with `Length`, or use `foreach`.

## Compare with

| | Array `T[]` | `List<T>` | Multi-dimensional `T[,]` | Jagged `T[][]` |
| --- | --- | --- | --- | --- |
| Size | Fixed | Grows | Fixed | Outer fixed, rows separate |
| Shape | Line | Line | Rectangle | Rows of any length |
| Best for | Fixed data, method results | Adding and removing | Fixed grids | Uneven groups |
| Count | `Length` | `Count` | `Length`, `GetLength(n)` | `Length` for rows |

## Where I used this

- Where in your project did you use a 2D grid, such as a seat map, a calendar or a report matrix?
- Did you ever get a `NullReferenceException` from a jagged array row? What was the fix?
- Do your methods return `null` or an empty array when there is no data? Which does your team prefer?
- Did you ever pass a list of IDs from C# to SQL Server? Did you use a table-valued parameter, `STRING_SPLIT` (SQL Server 2016 and later) or a loop?

## Remember this

- `int[,]` is a rectangle. `int[][]` is an array of arrays, and each row can differ.
- `Length` is all items. `GetLength(0)` is rows. `Rank` is the number of dimensions.
- Arrays are fixed size and always reference types. `Array.Resize` makes a new array.
- `Clone()` is a shallow copy. `==` compares references; use `SequenceEqual`.
- C# 8: `^1` is the last item, and `1..3` excludes index 3.
