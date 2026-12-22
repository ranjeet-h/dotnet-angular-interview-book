# String formatting, interpolation and parsing dates

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A user in India types "03/04/2026" for 3 April. The server runs with US settings and reads it as 4 March. A delivery is booked for the wrong month. Nobody sees an error.

Another app shows a price as "1234.5" instead of "₹1,234.50". A report saved on one server shows "12,5" on another, because that server uses a comma for decimals.

These bugs come from **culture**, which means the language and region rules for numbers and dates. Interviewers ask about formatting and date parsing because these bugs are common, silent and costly.

## The idea in plain words

Think of a dabbawala reading the codes on a tiffin box. The code "3-4" means one thing in Mumbai's system and something else in another city's system. A dabbawala who reads it with the wrong system sends the tiffin to the wrong office.

- The text is the code on the box.
- The **format string** is the agreed system for reading or writing it, like `dd/MM/yyyy`.
- The **culture** is the city. It decides the default system, like the date order and the decimal mark.

**Formatting** turns a value, like a number or a date, into text. **Parsing** turns text back into a value. Both depend on the format and the culture, so you should always choose them on purpose.

## How it works

1. **Every format call uses a culture.** If you do not pass one, .NET uses `CultureInfo.CurrentCulture`. That comes from the thread, which usually takes it from the server or the user's settings.
2. **A format string controls the shape.** Standard formats are one letter, like `N2` for a number with 2 decimals. Custom formats spell out the shape, like `dd-MMM-yyyy`.
3. **String interpolation**, `$"..."`, puts values into text. You can add a format after a colon: `$"{amount:N2}"`. You can add a width after a comma: `$"{name,-10}"`.
4. **Parsing reads text with a format and a culture.** `DateTime.Parse` guesses using the current culture. `DateTime.ParseExact` uses the exact format you give, so nothing is guessed.
5. **A `DateTime` has a `Kind`.** It is `Utc`, `Local` or `Unspecified`. The kind decides how time zone conversions work.
6. **`DateTimeOffset` stores the offset too**, like `+05:30` for India. So it always knows the exact moment in time.

```mermaid
flowchart LR
    U["User types 03/04/2026"] --> P{"Parse with which rules?"}
    P -->|"en-IN: day first"| A["3 April 2026"]
    P -->|"en-US: month first"| B["4 March 2026"]
    P -->|"ParseExact dd/MM/yyyy"| A
```

Format strings you must know:

| Format | Example code | Result (en-US culture) |
| --- | --- | --- |
| `N2` number, 2 decimals, group separators | `1234.5.ToString("N2")` | `1,234.50` |
| `C` currency | `1234.5m.ToString("C")` | `$1,234.50` |
| `F2` fixed point, no separators | `1234.5.ToString("F2")` | `1234.50` |
| `D5` whole number padded with zeros | `42.ToString("D5")` | `00042` |
| `X` hexadecimal | `255.ToString("X")` | `FF` |
| `yyyy-MM-dd` | `d.ToString("yyyy-MM-dd")` | `2026-12-22` |
| `dd-MMM-yyyy` | `d.ToString("dd-MMM-yyyy")` | `22-Dec-2026` |
| `HH:mm` 24-hour | `d.ToString("HH:mm")` | `14:05` |
| `hh:mm tt` 12-hour | `d.ToString("hh:mm tt")` | `02:05 PM` |
| `o` round-trip ISO 8601 | `DateTime.UtcNow.ToString("o")` | `2026-12-22T08:35:00.0000000Z` |

Watch the letters: `MM` is month, `mm` is minutes. `HH` is 24-hour, `hh` is 12-hour. In a custom format, `/` and `:` are not plain characters. They are replaced by the culture's date and time separators.

## Code you would write at work

Formatting for screens and for machines (C# 6 and later, so it works on .NET Framework 4.6):

```csharp
var india = new CultureInfo("en-IN");
decimal total = 1234567.5m;

string forUser = total.ToString("C", india);    // ₹ and Indian grouping: 12,34,567.50 (spacing can vary by OS)
string forFile = total.ToString("F2", CultureInfo.InvariantCulture); // "1234567.50" for CSV and logs

string line = $"{orderId,8} | {customer,-20} | {total:N2}"; // right-align, left-align, format
string status = $"Paid: {(isPaid ? "Yes" : "No")}";          // ternary needs brackets
string json = $"{{ \"id\": {orderId} }}";                     // {{ and }} print one brace

// .NET Framework 4.6 and later: force invariant culture for one interpolated string
string log = FormattableString.Invariant($"Total={total} at {DateTime.UtcNow:o}");
```

Parsing dates from users and files, without guessing:

```csharp
string[] formats = { "dd/MM/yyyy", "dd-MM-yyyy", "yyyy-MM-dd" };

if (DateTime.TryParseExact(input, formats, CultureInfo.InvariantCulture,
        DateTimeStyles.None, out DateTime dob))
{
    // "03/04/2026" is always 3 April here, on any server
}
else
{
    ModelState.AddModelError("Dob", "Use the format dd/MM/yyyy");
}
```

Saving and sending moments in time, as UTC:

```csharp
var placedAtUtc = DateTime.UtcNow;                        // store this in SQL Server datetime2
var ist = TimeZoneInfo.FindSystemTimeZoneById("India Standard Time"); // Windows ID
DateTime placedAtIst = TimeZoneInfo.ConvertTimeFromUtc(placedAtUtc, ist); // only for display

var now = DateTimeOffset.Now;            // 2026-12-22T14:05:00+05:30, keeps the offset
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 4.5 | `string.Format`, `ToString(format, culture)`, `Parse`, `ParseExact`, `TryParse`. `TryParseExact` and `DateTimeOffset` come in .NET 2.0 and 3.5. | "Formatting and parsing APIs have been stable since .NET 2.0." |
| C# 6 and .NET Framework 4.6 | String interpolation `$"..."` arrives. It compiles to `string.Format`. `FormattableString` lets you pick the culture. | "In our 4.6.1 project, interpolation uses the current culture unless we use `FormattableString.Invariant`." |
| C# 8 | `$@"..."` and `@$"..."` both work for verbatim interpolated strings. Before C# 8, only `$@` worked. | "Order of `$` and `@` does not matter any more." |
| .NET Core 3.0 | `double.ToString()` gives the shortest text that reads back to the same number. Some printed results changed from .NET Framework. | "Double output can differ between Framework and Core. Do not compare doubles as text." |
| .NET 5 | On Windows 10 (May 2019 update) and later, culture data comes from ICU, a common library. Some culture formats changed, like date patterns or separators. | "Never depend on the default culture format. Pass an explicit format." |
| .NET 6 and C# 10 | `DateOnly` and `TimeOnly` types. Faster interpolation with handlers. `string.Create(CultureInfo.InvariantCulture, $"...")`. Time zone lookups accept both Windows and IANA IDs on most systems. | "For a birth date, I use `DateOnly`, so there is no time or time zone." |
| .NET 7 and C# 11 | Raw interpolated strings: `$"""..."""`. Use `$$"""` when the text has its own braces, like JSON. | "Raw strings make SQL and JSON templates easy to read." |
| .NET 8 to .NET 10 and later | `TimeProvider` lets tests fake the current time. Formatting rules are unchanged. | "We inject `TimeProvider` instead of calling `DateTime.UtcNow` directly, so tests can control time." |

## Interview questions

### Q1. What are the ways to build a formatted string in C#? Which do you use?

**Say this first:** There are four common ways: joining with `+`, `string.Format`, string interpolation with `$`, and `StringBuilder.AppendFormat`. I use interpolation for normal code, because it is the easiest to read. I use `StringBuilder` when I build text in a loop.

<details>
<summary>Deeper answer</summary>

```csharp
string a = "Order " + id + " for " + name;               // fine for short joins
string b = string.Format("Order {0} for {1}", id, name); // older style, index can be wrong
string c = $"Order {id} for {name}";                      // C# 6 and later, clear
var sb = new StringBuilder();
sb.AppendFormat("Order {0} for {1}", id, name);          // many lines in a loop
```

`string.Format` has a risk. If you add a value but forget to change the numbers, the text is wrong. If the numbers are wrong, it throws a `FormatException` at run time. Interpolation puts each value where it is used, so this cannot happen.

All of them use the current culture unless you pass one. For logs, files and APIs, I pass `CultureInfo.InvariantCulture`.

</details>

**Follow-ups:**
- What does `{0,-10}` mean? (Left-align the value in 10 characters. A positive number right-aligns.)
- How do you print a brace inside an interpolated string? (Write it twice: `{{` or `}}`.)

**Avoid saying:** "Interpolation is only for simple values." It supports formats, widths and full expressions.

### Q2. How does string interpolation work under the hood?

**Say this first:** Before C# 10, the compiler turns `$"..."` into a `string.Format` call, or `string.Concat` when every value is a string. Since C# 10, it uses an **interpolated string handler** that writes values straight into a buffer. That avoids boxing and extra strings.

<details>
<summary>Deeper answer</summary>

If you assign an interpolated string to `FormattableString` or `IFormattable`, the compiler keeps the format and values apart. Then you choose the culture later:

```csharp
FormattableString f = $"Total: {total:N2}";
string invariant = f.ToString(CultureInfo.InvariantCulture);
string indian = f.ToString(new CultureInfo("en-IN"));
```

EF Core uses the same idea. `FromSqlInterpolated($"... WHERE Id = {id}")` gets the values apart from the text. It turns each value into a SQL parameter, so it is safe from SQL injection.

</details>

**Follow-ups:**
- Is `$"{a}{b}"` slower than `a + b`? (Not in a way that matters. Both make one new string.)
- What is a constant interpolated string? (C# 10 allows `const string` with `$"..."` if every value is itself a constant string.)

**Avoid saying:** "Interpolation is always slower than `+`." On .NET 6 and later it is often faster, because it avoids boxing.

### Q3. How do you parse "03/04/2026" safely?

**Say this first:** I never use `DateTime.Parse` alone, because it guesses from the server culture. With US settings, it reads 4 March. With Indian settings, it reads 3 April. I use `DateTime.TryParseExact` with the exact format and `CultureInfo.InvariantCulture`.

<details>
<summary>Deeper answer</summary>

```csharp
bool ok = DateTime.TryParseExact("03/04/2026", "dd/MM/yyyy",
    CultureInfo.InvariantCulture, DateTimeStyles.None, out var date);
// ok = true, date = 3 April 2026, on every server
```

Why `InvariantCulture`? In a custom format, `/` means "the culture's date separator". Some cultures use `-` or `.` as the separator. With `InvariantCulture`, `/` is always a slash. You can also write `'/'` in quotes to force a real slash.

The best fix is to avoid parsing text dates at all. Use a date picker in the UI. Send ISO 8601 text, like `2026-04-03`, from Angular to the API. JSON serializers read ISO 8601 without guessing.

</details>

**Follow-ups:**
- What is the difference between `Parse` and `ParseExact`? (`Parse` tries many shapes using the culture. `ParseExact` accepts only the formats you give.)
- How do you accept two formats? (Pass a `string[]` of formats to `TryParseExact`.)

**Avoid saying:** "`DateTime.Parse` is fine, the server is in India." Cloud servers in Azure often run with US or invariant settings.

### Q4. What is the difference between DateTime and DateTimeOffset? What is DateTimeKind?

**Say this first:** A `DateTime` is a date and time with a `Kind` flag: `Utc`, `Local` or `Unspecified`. It does not store which time zone "local" was. A `DateTimeOffset` stores the date, the time and the offset from UTC, like `+05:30`. So it always points to one exact moment.

<details>
<summary>Deeper answer</summary>

| | `DateTime` | `DateTimeOffset` |
| --- | --- | --- |
| Stores | Ticks plus `Kind` | Ticks plus offset, like `+05:30` |
| Knows the exact moment | Only if `Kind` is `Utc` | Always |
| SQL Server match | `datetime2` (or old `datetime`) | `datetimeoffset` |
| Good for | UTC values, local-only dates | Events from many time zones |

A common trap: `DateTime.Parse("2026-12-22T10:00:00Z")` converts the value to the server's local time and sets `Kind` to `Local`. Pass `DateTimeStyles.RoundtripKind` or `AdjustToUniversal` to keep it as UTC.

My rule: store moments as UTC, in `datetime2` or `datetimeoffset`. Convert to India Standard Time only when showing it to the user.

</details>

**Follow-ups:**
- What is the offset of India Standard Time? (+05:30. India has no daylight saving.)
- When would you use `DateOnly`? (For dates with no time, like a birth date or a holiday. It came in .NET 6.)

**Avoid saying:** "`DateTime.Now` is fine for saving to the database." It depends on the server's time zone. Use `DateTime.UtcNow`.

### Q5. Why does "dd/mm/yyyy" print the wrong value?

**Say this first:** Because lowercase `mm` means minutes, not month. Month is uppercase `MM`. The same trap exists with `HH` for 24-hour and `hh` for 12-hour time. These letters are case-sensitive.

<details>
<summary>Deeper answer</summary>

```csharp
var d = new DateTime(2026, 4, 3, 14, 5, 0);
Console.WriteLine(d.ToString("dd/mm/yyyy", CultureInfo.InvariantCulture)); // 03/05/2026, 05 is minutes
Console.WriteLine(d.ToString("dd/MM/yyyy", CultureInfo.InvariantCulture)); // 03/04/2026
Console.WriteLine(d.ToString("hh:mm", CultureInfo.InvariantCulture));      // 02:05, no AM/PM
Console.WriteLine(d.ToString("HH:mm", CultureInfo.InvariantCulture));      // 14:05
```

Other letters to know: `ddd` is the short day name, like "Fri". `MMM` is the short month name, like "Apr". `tt` is AM or PM. `fff` is milliseconds. `yy` is a two-digit year, which can be read wrong, so avoid it for data.

</details>

**Follow-ups:**
- What does `"D"` alone print? (The long date pattern of the culture, like "Friday, April 3, 2026" in en-US.)
- Is `"MMM"` the same in every culture? (No. Month names follow the culture's language.)

**Avoid saying:** "Format letters are not case-sensitive." `M` and `m` mean different things.

### Q6. When do you use InvariantCulture and when CurrentCulture?

**Say this first:** I use `CurrentCulture` for text that a person reads on screen, so it follows their language and region. I use `InvariantCulture` for text that a machine reads, like logs, CSV files, JSON, config values and API payloads. That way the data reads back the same on every server.

<details>
<summary>Deeper answer</summary>

The bug looks like this. A server with German settings writes `12,5` for 12.5 into a CSV file. A server with US settings reads `12,5` as 125, or fails. With `InvariantCulture`, the decimal mark is always a dot.

```csharp
// Machine data: always the same
string csvValue = price.ToString(CultureInfo.InvariantCulture);
decimal back = decimal.Parse(csvValue, CultureInfo.InvariantCulture);

// Human data: follows the user
string shown = price.ToString("C", new CultureInfo("en-IN")); // ₹ and Indian grouping
```

In ASP.NET Core, you set the request culture with `UseRequestLocalization`. In ASP.NET MVC 5, you set it in `web.config` with the `<globalization>` element, or per request in code.

</details>

**Follow-ups:**
- How does Indian number grouping look? (`12,34,567.50` with the `en-IN` culture, grouped in lakhs and crores.)
- What does code analysis rule CA1305 warn about? (Calling a format or parse method without an `IFormatProvider`, such as a culture.)

**Avoid saying:** "Culture only matters for translation." It changes numbers, dates and even parsing.

### Q7. How do you send dates between Angular, Web API and SQL Server without time zone bugs?

**Say this first:** I keep moments in UTC everywhere and convert only at the edges. Angular sends ISO 8601 text, like `2026-12-22T08:35:00Z`. The API reads it as UTC and saves it in SQL Server as `datetime2` or `datetimeoffset`. Angular's `DatePipe` shows it in the user's local time.

<details>
<summary>Deeper answer</summary>

The flow:

1. Angular sends `date.toISOString()`, which is always UTC with a `Z`.
2. `System.Text.Json` or Newtonsoft.Json reads ISO 8601 text without guessing.
3. The API stores `DateTime.UtcNow` or the received UTC value. In SQL Server, I use `SYSUTCDATETIME()` instead of `GETDATE()`, because `GETDATE()` returns the server's local time.
4. For a date with no time, like a birth date, I send only `2026-04-03`. In .NET 6 and later, I map it to `DateOnly` and to a SQL Server `date` column.

A common bug: Angular sends a date picked at midnight in India. As UTC it becomes the day before at 18:30. If the API keeps only the date part, it saves the wrong day. The fix is to send a plain date without time for date-only fields.

</details>

**Follow-ups:**
- What does SQL Server's `AT TIME ZONE` do? (It converts a value to a named time zone, like `'India Standard Time'`. It came in SQL Server 2016.)
- What is the range problem with the old SQL Server `datetime` type? (It starts at the year 1753 and rounds to about 3 milliseconds. `datetime2` fixes both.)

**Avoid saying:** "We save local time because all our users are in India." Servers, Azure regions and future users may not be.

## Mistakes in real projects

1. **`DateTime.Parse` on user input.** Day and month swap on a server with other settings. Fix: `TryParseExact` with a fixed format and `InvariantCulture`, or a date picker.
2. **`mm` instead of `MM`.** Reports show minutes in place of the month. Fix: check format strings in code review, and add a unit test for each format.
3. **Saving `DateTime.Now`.** Times shift when the server moves to an Azure region with another time zone. Fix: save UTC, convert for display only.
4. **No culture on machine data.** CSV and config values break on servers with other settings. Fix: pass `CultureInfo.InvariantCulture`, and turn on analyzer rule CA1305.
5. **Date-only fields sent as midnight UTC.** The saved date is one day early for Indian users. Fix: send and store a plain date, like `2026-04-03`, with `DateOnly` or SQL Server `date`.

## Compare with

| | `DateTime.Parse` | `DateTime.ParseExact` | `DateTime.TryParseExact` |
| --- | --- | --- | --- |
| Format | Guessed from culture | Exactly what you give | Exactly what you give |
| Bad input | Throws `FormatException` | Throws `FormatException` | Returns `false` |
| Safe on any server | No | Yes, with `InvariantCulture` | Yes, with `InvariantCulture` |
| Use for | Trusted, known text only | Files with one fixed format | User input and imports |

## Where I used this

- Did you ever see a day and month swap bug? Where did the text come from, and how did you fix it?
- Which SQL Server date types does your project use: `datetime`, `datetime2` or `datetimeoffset`? Do you store UTC or local time?
- How does your Angular app send dates to the API? Did you ever see a date shift by one day?
- Where do you format money for Indian users? Do you use the `en-IN` culture or a fixed format?

## Remember this

- Interpolation `$"{x:N2}"` uses the current culture unless you choose one.
- Machine text uses `InvariantCulture`. Screen text uses the user's culture.
- Parse dates with `TryParseExact` and a fixed format. `Parse` guesses.
- `MM` is month, `mm` is minutes. `HH` is 24-hour, `hh` is 12-hour.
- Store moments as UTC. Use `DateTimeOffset` or `datetime2`, and `DateOnly` for date-only values.
