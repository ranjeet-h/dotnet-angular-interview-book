# string vs StringBuilder, and immutability

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A nightly job builds a CSV file of 50,000 rows. The code adds each row with `csv += line;`. The job takes many minutes and uses a lot of memory. A teammate changes one line to use `StringBuilder`, and the job finishes in about a second.

The reason is that a `string` in C# can never change. Every `+=` creates a brand new string and copies all the old text into it. This is one of the most asked C# questions, in every round from fresher to senior.

## The idea in plain words

Think of a printed railway ticket. If you want to change the date, you cannot write on it. The counter prints a new ticket, and the old one goes in the bin. Do that 50,000 times, and you waste a lot of paper.

A `StringBuilder` is like a whiteboard. You keep writing, erasing and adding on the same board. When you are done, you take one photo of it. That photo is the final string.

**Immutable** means "cannot be changed after it is created". A `string` is immutable. A `StringBuilder` is a **mutable** buffer, which means a block of memory you can change, for building text step by step.

## How it works

1. **A string is a reference type.** The variable holds an address of a string object on the heap.
2. **Every change makes a new string.** `ToUpper()`, `Replace()`, `Substring()` and `+` never touch the old string. They return a new one.
3. **`+=` in a loop copies again and again.** Each round copies all the text built so far. So the total work grows with the square of the number of rows.
4. **`StringBuilder` keeps a buffer with spare room.** `Append` writes into the spare room. When the buffer is full, it adds more room. It does not copy all the old text each time.
5. **`ToString()` creates the final string once.** You call it at the end.
6. **The compiler helps with simple `+`.** A line like `a + b + c + d` becomes one call to `string.Concat`. That makes only one new string. So a few `+` on one line are fine.

```mermaid
flowchart TD
    subgraph Plus["s += x, three times"]
        A1["'A'"] --> A2["new 'AB' (copy A)"] --> A3["new 'ABC' (copy AB)"] --> A4["new 'ABCD' (copy ABC)"]
    end
    subgraph SB["StringBuilder.Append, three times"]
        B1["buffer: A _ _ _ ..."] --> B2["buffer: A B _ _ ..."] --> B3["buffer: A B C D ..."] --> B4["ToString once"]
    end
```

## Code you would write at work

Building a large text in a loop (any .NET version):

```csharp
// Slow: each += copies the whole CSV built so far
string csv = "";
foreach (var o in orders)
    csv += $"{o.Id},{o.Customer},{o.Total}\n";

// Fast: one growing buffer, one final string
var sb = new StringBuilder(capacity: orders.Count * 40); // a size guess avoids regrowing
sb.AppendLine("Id,Customer,Total");
foreach (var o in orders)
{
    sb.Append(o.Id).Append(',')
      .Append(o.Customer).Append(',')
      .Append(o.Total).AppendLine();   // Append(int) and Append(decimal) do not box
}
string result = sb.ToString();
```

When `+` is fine, and when a helper is better:

```csharp
string fullName = first + " " + last;            // one string.Concat call, fine
string tags = string.Join(", ", tagList);        // better than a loop for a simple list
bool same = string.Equals(a, b, StringComparison.OrdinalIgnoreCase); // no new strings
if (string.IsNullOrWhiteSpace(input)) { }        // .NET Framework 4.0 and later
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 3.5 | `string` is immutable. `StringBuilder` keeps one buffer and copies it into a bigger one when full. | "Strings were always immutable in .NET." |
| .NET Framework 4.0 | `StringBuilder` was rewritten to use a chain of buffer pieces, called **chunks**. Growing adds a new chunk and does not copy the old text. `Clear()` and `string.IsNullOrWhiteSpace` arrive. | "Since .NET 4.0, `StringBuilder` grows by adding chunks." |
| .NET Core 2.1 | `Span<T>` and `string.Create` arrive. You can work on parts of a string without creating new strings. | "For hot code, I slice with `AsSpan()` to avoid new strings." |
| .NET 5 | On Windows 10 (May 2019 update) and later, culture-aware string methods now use ICU, a common world-wide library for language rules. Some results changed. For example, `"a\r\nb".IndexOf("\n")` returns -1. | "I always pass `StringComparison.Ordinal` for technical text, so ICU changes do not affect us." |
| C# 10 (.NET 6) | **Interpolated string handlers**. `$"..."` builds text without boxing. `sb.Append($"{id}:{name}")` writes straight into the builder. | "Since .NET 6, interpolation is fast, even inside `StringBuilder.Append`." |
| C# 11 (.NET 7) | Raw string literals with `"""` for multi-line text like JSON or SQL. UTF-8 literals with the `u8` suffix. | "Raw strings make embedded SQL and JSON easy to read." |
| .NET 8 to .NET 10 and later | Same rules. `string` stays immutable. | "The `+=` in a loop rule still holds." |

## Interview questions

### Q1. What is the difference between string and StringBuilder?

**Say this first:** A `string` is immutable, so every change creates a new string object. A `StringBuilder` is a mutable buffer that you change in place. I use `StringBuilder` when I build text in a loop or in many steps. I use `string` for normal values and a few joins.

<details>
<summary>Deeper answer</summary>

| | `string` | `StringBuilder` |
| --- | --- | --- |
| Can change | No | Yes |
| Namespace | `System` | `System.Text` |
| Each change | New object | Same object |
| Thread-safe | Yes, because it cannot change | No |
| Equality with `==` | Compares text | Compares references |
| Best for | Values, keys, a few joins | Loops, big text, many steps |

`StringBuilder` is not always faster. For two or three joins, creating the builder costs more than it saves. A common rule: use `StringBuilder` when the number of joins is large or not known in advance.

</details>

**Follow-ups:**
- What is the default capacity of a `StringBuilder`? (16 characters. It grows when needed.)
- Is `StringBuilder` thread-safe? (No. Use one per thread, or a lock.)

**Avoid saying:** "`StringBuilder` is always better than `string`." For a few joins, `+` or `string.Concat` is fine and clearer.

### Q2. Why is string immutable in .NET?

**Say this first:** Because many parts of the code can share one string safely. No one can change it under you. That makes strings thread-safe, safe as `Dictionary` keys, and safe to share through interning.

<details>
<summary>Deeper answer</summary>

Main reasons:

- **Thread safety.** Many threads can read the same string with no lock.
- **Stable hash codes.** A `Dictionary<string, T>` stores keys by their hash code. If a key could change, the dictionary could never find it again.
- **Interning.** .NET keeps one copy of each string literal. This is only safe if no one can change it.
- **Security.** A file path or connection string checked once cannot be changed after the check.

The cost is that changes create new strings, which adds work for the garbage collector. `StringBuilder` and `Span<char>` exist for those cases.

</details>

**Follow-ups:**
- If strings are immutable, how does `s += "x"` work? (It creates a new string and points `s` to it. The old one becomes garbage.)
- Can you change a string with unsafe code? (Technically yes, but it breaks interning and is never done in real code.)

**Avoid saying:** "`s += "x"` changes the string." It changes the variable, not the string.

### Q3. What is string interning?

**Say this first:** Interning means .NET keeps one shared copy of each string literal in a table called the **intern pool**. If you write `"Paid"` in ten places, all ten use the same object. Strings built at run time are not interned unless you call `string.Intern`.

<details>
<summary>Deeper answer</summary>

```csharp
string a = "hello";
string b = "hello";
string c = new string("hello".ToCharArray());    // built at run time

Console.WriteLine(ReferenceEquals(a, b));        // True: same interned literal
Console.WriteLine(ReferenceEquals(a, c));        // False: different object
Console.WriteLine(a == c);                       // True: == compares text
Console.WriteLine(ReferenceEquals(a, string.Intern(c))); // True
```

Interned strings stay in memory until the process ends. So calling `string.Intern` on lots of user data can waste memory. In real projects, I almost never call it.

</details>

**Follow-ups:**
- Is `string.Empty` the same object as `""`? (Yes, in practice. Both refer to the one empty string.)
- What does `(object)a == (object)c` print? (False. Casting to `object` makes `==` compare references.)

**Avoid saying:** "All strings are interned." Only literals and constants, plus strings you intern yourself.

### Q4. How does == work for strings? Is it a value or reference comparison?

**Say this first:** For `string`, `==` compares the text, because the `string` class overloads the operator. So two different objects with the same text are equal. But if both sides are typed as `object`, `==` compares references instead.

<details>
<summary>Deeper answer</summary>

```csharp
string x = "abc";
string y = new string(new[] { 'a', 'b', 'c' });
object ox = x, oy = y;

Console.WriteLine(x == y);        // True: string's == compares text
Console.WriteLine(x.Equals(y));   // True
Console.WriteLine(ox == oy);      // False: object's == compares references
Console.WriteLine(ox.Equals(oy)); // True: Equals is virtual, so string's version runs
```

Operator overloads are chosen at compile time, from the declared type. `Equals` is a virtual method, so it uses the real type at run time. This is a favourite trick question.

For user-facing text, I compare with a `StringComparison` value, like `OrdinalIgnoreCase`. That avoids `ToLower()`, which creates new strings and can fail for some languages.

</details>

**Follow-ups:**
- Why is `a.ToLower() == b.ToLower()` a bad way to ignore case? (It creates two new strings, and culture rules like the Turkish "i" can break it.)
- What is the difference between `Ordinal` and `CurrentCulture` comparison? (Ordinal compares the raw character codes. Culture uses language rules.)

**Avoid saying:** "`==` on strings always compares references, like other classes." `string` overloads it.

### Q5. Is string a value type or a reference type?

**Say this first:** `string` is a reference type. It lives on the heap and can be `null`. But it behaves like a value type in two ways. It is immutable, and `==` compares the text. That is why people often get this question wrong.

<details>
<summary>Deeper answer</summary>

When you pass a string to a method, the method gets a copy of the reference. The method cannot change the caller's string, because no one can change any string. It can only point its own parameter to a new string:

```csharp
void AddSuffix(string s) { s += "-X"; }   // only the local s changes

string code = "A1";
AddSuffix(code);
Console.WriteLine(code);   // "A1"
```

To change the caller's variable, return the new string, or use `ref`.

</details>

**Follow-ups:**
- What is the default value of a `string` field? (`null`, not `""`.)
- What is the difference between `IsNullOrEmpty` and `IsNullOrWhiteSpace`? (The second also treats spaces, tabs and new lines as empty.)

**Avoid saying:** "`string` is a value type because it acts like one." It is a reference type that happens to be immutable.

### Q6. When would you not use StringBuilder?

**Say this first:** For a small, fixed number of joins on one line, like `first + " " + last`. The compiler turns that into one `string.Concat` call. For joining a list, `string.Join` is clearer. For formatting, string interpolation is clearer. `StringBuilder` is for loops and text built in many steps.

<details>
<summary>Deeper answer</summary>

```csharp
string a = first + " " + last;                // fine: one Concat call
string b = string.Join(",", ids);             // fine: built for this job
string c = $"Order {id} for {name}";          // fine: readable, fast since C# 10

var sb = new StringBuilder();
foreach (var line in lines) sb.AppendLine(line); // StringBuilder: many unknown steps
```

Also, do not call `sb.ToString()` inside the loop. Each call creates a full new string, which defeats the purpose.

</details>

**Follow-ups:**
- What does the compiler do with `s = s + a + b;`? (One `string.Concat(s, a, b)` call.)
- What is `string.Create` for? (Building a string of known length directly in its final memory, in hot code.)

**Avoid saying:** "Never use `+` with strings." It is fine outside loops.

### Q7. Why should you never build SQL queries by joining strings?

**Say this first:** Because user input becomes part of the SQL text. Someone can type `' OR 1=1 --` and change the query. This is called **SQL injection**. The fix is to use parameters, such as `SqlParameter` in ADO.NET, or EF and Dapper parameters.

<details>
<summary>Deeper answer</summary>

```csharp
// Dangerous: input goes straight into the SQL text
var sql = "SELECT * FROM Users WHERE Email = '" + email + "'";

// Safe: the value is sent separately; SQL Server never runs it as code
using (var cmd = new SqlCommand("SELECT * FROM Users WHERE Email = @Email", conn))
{
    cmd.Parameters.Add("@Email", SqlDbType.NVarChar, 256).Value = email;
    // ...
}
```

Parameters also help speed. SQL Server can reuse the cached plan for the same query text. With joined strings, each different value looks like a new query. In EF Core, `FromSqlInterpolated` turns `{email}` into a parameter, but `FromSqlRaw` with string joining does not.

</details>

**Follow-ups:**
- Is a stored procedure safe from SQL injection? (Only if it does not build dynamic SQL with joined strings inside. Use `sp_executesql` with parameters there.)
- Why use `Parameters.Add` with a type instead of `AddWithValue`? (`AddWithValue` guesses the type and size, which can hurt plan reuse and index use.)

**Avoid saying:** "Escaping quotes is enough." There are many ways around manual escaping.

## Mistakes in real projects

1. **`+=` inside a loop.** Building a report or CSV takes minutes. Fix: use `StringBuilder`, or `string.Join` for simple lists.
2. **`ToLower()` or `ToUpper()` to compare.** It creates new strings and can break for some languages. Fix: `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)`.
3. **Culture-aware methods on technical text.** `IndexOf("\n")` behaves differently after moving to .NET 5 or later. Fix: pass `StringComparison.Ordinal` for keys, codes, paths and file data.
4. **Calling `sb.ToString()` inside the loop.** It makes a full string every round. Fix: call it once at the end.
5. **Building SQL by joining strings.** This opens the door to SQL injection. Fix: always use parameters.

## Compare with

| | `string` with `+` | `StringBuilder` | `string.Join` / `string.Concat` | Interpolation `$"..."` |
| --- | --- | --- | --- | --- |
| Best for | 2 to 4 values on one line | Loops, many steps | Joining a list | Readable formatting |
| New strings created | One per `+` statement | One at `ToString()` | One | One |
| Readability | Good for short joins | More code | Very good | Very good |
| Since | .NET 1.0 | .NET 1.0 | .NET 1.0 (`Join` with `IEnumerable` in 4.0) | C# 6 |

## Where I used this

- Where in your project do you build big text, such as CSV export, email bodies or report HTML? Do you use `StringBuilder` there?
- Did you ever fix a slow job or a high-memory page caused by string joining in a loop?
- How does your team compare strings while ignoring case? Do you use `StringComparison`?
- Did you ever find, or fix, SQL built by joining strings? What did you change it to?

## Remember this

- `string` is an immutable reference type. Every change makes a new string.
- Use `StringBuilder` in loops and for text built in many steps. Call `ToString()` once.
- A few `+` on one line become one `string.Concat`, which is fine.
- `==` on strings compares text. Cast to `object`, and it compares references.
- Compare with `StringComparison.Ordinal` or `OrdinalIgnoreCase`, not `ToLower()`.
