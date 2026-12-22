# Regular expressions

> Type: A · Level: Mid · Asked in: backend, frontend, full stack · Checked on: 2026-12-22

## Why this exists

A sign-up form must accept only a valid Indian mobile number, a PAN card number and a PIN code. You could write loops that check each character: "Is it 10 characters? Is the first one 6 to 9? Are the rest digits?" That is 20 lines for each field, and easy to get wrong.

A **regular expression** does the same check in one line: `^[6-9][0-9]{9}$`. Regular expressions also find, extract and replace text, like pulling invoice numbers out of an email or masking a phone number in logs.

## The idea in plain words

Think of a stencil for writing vehicle number plates. The stencil has slots: two letters, then two digits, then letters, then four digits. You hold any plate against it. If every character fits its slot, the plate is valid.

- The stencil is the **pattern**.
- Holding a plate against it is **matching**.
- Copying out only the four-digit part is a **capture group**.

A **regular expression (regex)** is a short pattern that describes what text should look like. In .NET, the `System.Text.RegularExpressions.Regex` class uses it to check, find, split or replace text.

## How it works

You build a pattern from small pieces. Each piece matches some characters.

| Piece | Meaning | Example | Matches |
| --- | --- | --- | --- |
| `abc` | These exact letters | `cat` | "cat" |
| `[6-9]` | One character from the set | `[aeiou]` | one vowel |
| `[^0-9]` | One character not in the set | `[^ ]` | anything but a space |
| `\d`, `\w`, `\s` | Digit, word character, white space | `\d\d` | "42" |
| `.` | Any character except a new line | `a.c` | "abc", "a-c" |
| `*`, `+`, `?` | 0 or more, 1 or more, 0 or 1 of the piece before | `\d+` | "7", "2026" |
| `{n}`, `{n,m}` | Exactly n, or n to m times | `\d{6}` | "411001" |
| `^`, `$` | Start and end of the text | `^\d+$` | text that is only digits |
| `( )` | A group you can capture | `(\d{4})-(\d{2})` | "2026-12" |
| `(?<name> )` | A named group | `(?<year>\d{4})` | "2026" as "year" |
| `a\|b` | a or b | `cat\|dog` | "cat" or "dog" |
| `\.` | A real dot (escape it) | `\.com` | ".com" |

The steps when .NET runs a regex:

1. It reads the pattern and turns it into an internal program. This costs time, so reuse a `Regex` object.
2. It walks through the input from left to right and tries to match the pattern at each position.
3. When one way fails, it goes back and tries another way. This is called **backtracking**. It makes regex powerful, but some bad patterns can backtrack for a very long time.
4. It returns the result: true or false for `IsMatch`, a `Match` for `Match`, or the new string for `Replace`.

**Quantifiers** like `+` and `*` are **greedy** by default. They take as much text as they can. Add `?` after them, like `+?`, to make them **lazy**: they take as little as they can.

## Code you would write at work

Validating input on .NET Framework 4.6.1. Keep the `Regex` in a static field, so it is built once:

```csharp
public static class Validators
{
    // Built once, reused. A timeout stops a bad input from hanging the request.
    private static readonly Regex Mobile = new Regex(@"^[6-9][0-9]{9}\z", RegexOptions.None, TimeSpan.FromSeconds(1));
    private static readonly Regex Pan    = new Regex(@"^[A-Z]{5}[0-9]{4}[A-Z]\z", RegexOptions.None, TimeSpan.FromSeconds(1));
    private static readonly Regex Pin    = new Regex(@"^[1-9][0-9]{5}\z", RegexOptions.None, TimeSpan.FromSeconds(1));

    public static bool IsMobile(string s) => s != null && Mobile.IsMatch(s); // IsMatch throws on null
    public static bool IsPan(string s)    => s != null && Pan.IsMatch(s);
    public static bool IsPin(string s)    => s != null && Pin.IsMatch(s);
}
```

The same in .NET 7 and later, with the regex **source generator**. The compiler writes fast matching code at build time:

```csharp
public static partial class Validators
{
    [GeneratedRegex(@"^[6-9][0-9]{9}\z")]
    private static partial Regex MobileRegex();   // the body is generated for you

    public static bool IsMobile(string s) => s is not null && MobileRegex().IsMatch(s);
}
```

Extracting parts with named groups:

```csharp
var m = Regex.Match("INV-2026-00042", @"^INV-(?<year>\d{4})-(?<num>\d+)$");
if (m.Success)
{
    string year = m.Groups["year"].Value;   // "2026"
    int number = int.Parse(m.Groups["num"].Value); // 42
}
```

Replacing text. These are common in logs and data cleaning:

```csharp
// Mask all but the last 4 digits. The lookahead (?=\d{4}) means "4 more digits follow".
string masked = Regex.Replace("9876543210", @"\d(?=\d{4})", "*");      // "******3210"

// Change date format with groups. $1 is the first group, $3 the third.
string ddmm = Regex.Replace("2026-12-25", @"(\d{4})-(\d{2})-(\d{2})", "$3/$2/$1"); // "25/12/2026"

// Many spaces or tabs become one space.
string clean = Regex.Replace("a   b \t c", @"\s+", " ");                  // "a b c"
```

The same rule in an ASP.NET model, so both MVC 5 and ASP.NET Core validate it:

```csharp
public class KycForm
{
    [Required]
    [RegularExpression(@"^[A-Z]{5}[0-9]{4}[A-Z]$", ErrorMessage = "Enter a valid PAN, like ABCDE1234F")]
    public string Pan { get; set; }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `Regex` with `IsMatch`, `Match`, `Matches`, `Replace`, `Split`. `RegexOptions.Compiled` builds IL code for speed. Match timeouts exist since 4.5. | "On 4.6.1 we keep regexes in static fields, with a timeout for user input." |
| .NET Core 1.0 to 6 | Same API. The regex engine got faster over these versions. | "Same code; it runs faster on newer .NET." |
| .NET 7 and later | `[GeneratedRegex]` source generator. `RegexOptions.NonBacktracking`, which avoids long backtracking. New span-based methods like `EnumerateMatches` and `IsMatch(ReadOnlySpan<char>)`. | "On .NET 7+, we use GeneratedRegex for fixed patterns. NonBacktracking protects against ReDoS." |
| Angular (all versions) | `Validators.pattern(...)`. A string pattern gets `^` and `$` added for you. A `RegExp` object is used as written. | "Angular adds the anchors only when you pass a string." |

## Interview questions

### Q1. What is a regular expression? When do you use one?

**Say this first:** A regular expression is a pattern that describes what text should look like. I use it to validate input like mobile numbers and PAN, to extract parts of text, and to clean or mask text. For simple checks like "contains" or "starts with", I use normal string methods instead.

<details>
<summary>Deeper answer</summary>

In .NET, the `Regex` class is in `System.Text.RegularExpressions`. A regex is the right tool when the rule is about the shape of text. It is the wrong tool for structured formats like HTML, JSON or full email rules. Use a real parser or a built-in validator for those. A regex that nobody can read is a maintenance risk, so add a comment that explains it.

</details>

**Follow-ups:**
- Why do we write regex patterns as `@"..."` strings in C#? (A verbatim string, so `\d` does not need to be written `\\d`.)
- Where else do you use regex? (Angular validators, find and replace in Visual Studio, log searches in Azure Log Analytics)

**Avoid saying:** "Regex is the best way to parse HTML." It is not.

### Q2. What is the difference between IsMatch, Match and Matches?

**Say this first:** `IsMatch` returns true or false. `Match` returns the first match, with its groups and position. `Matches` returns all matches in the text.

<details>
<summary>Deeper answer</summary>

```csharp
string text = "Orders 101, 205 and 309";
bool any = Regex.IsMatch(text, @"\d+");             // true
Match first = Regex.Match(text, @"\d+");            // first.Value == "101"
var all = Regex.Matches(text, @"\d+")
               .Cast<Match>()                       // needed on .NET Framework; optional on .NET Core 2.0+
               .Select(x => x.Value);               // "101", "205", "309"
```

Always check `match.Success` before you read its groups. `Matches` is lazy: it finds the matches as you loop over them.

</details>

**Follow-ups:**
- What does `Regex.Split` do that `string.Split` cannot? (split on a pattern, like any amount of white space)

**Avoid saying:** "Match returns all matches."

### Q3. Write a regex for a 10-digit Indian mobile number.

**Say this first:** `^[6-9][0-9]{9}$`. The first digit must be 6, 7, 8 or 9. Then exactly nine more digits. `^` and `$` make sure the whole text matches, not just a part of it.

<details>
<summary>Deeper answer</summary>

Without the anchors, `[6-9][0-9]{9}` would also match inside "my number is 98765432101234". Two .NET details matter:

- `\d` in .NET matches any Unicode digit, including Devanagari digits like "९". For Indian forms, `[0-9]` is safer than `\d`.
- `$` in .NET also matches just before a final new line. So `"9876543210\n"` passes `^...$`. Use `\z` for a strict end of text.

To allow an optional +91 or 0 prefix: `^(?:\+91|0)?[6-9][0-9]{9}$`. Here `(?: )` is a group that does not capture.

</details>

**Follow-ups:**
- Write a regex for PAN. (`^[A-Z]{5}[0-9]{4}[A-Z]$`)
- Write a regex for a 6-digit PIN code. (`^[1-9][0-9]{5}$`)
- Write a regex for an IFSC code. (`^[A-Z]{4}0[A-Z0-9]{6}$`)

**Avoid saying:** "`\d{10}` is enough." It allows numbers starting with 0 to 5, and Unicode digits.

### Q4. What is the difference between greedy and lazy quantifiers?

**Say this first:** A greedy quantifier, like `.+`, takes as much text as it can. A lazy quantifier, like `.+?`, takes as little as it can. On "&lt;b&gt;bold&lt;/b&gt;", the pattern `<.+>` matches the whole string, but `<.+?>` matches only "&lt;b&gt;".

<details>
<summary>Deeper answer</summary>

Greedy is the default for `*`, `+`, `?` and `{n,m}`. Add `?` to make each one lazy: `*?`, `+?`, `??`, `{n,m}?`. A lazy pattern can still backtrack. Often the clearest fix is a negated set. For example, `<[^>]+>` means "a `<`, then anything that is not `>`, then `>`". It is clear and fast.

</details>

**Follow-ups:**
- What does `[^>]` mean? (any character except `>`)

**Avoid saying:** "Lazy means the regex runs slower." It only changes how much it takes.

### Q5. What are groups, named groups and backreferences?

**Say this first:** Parentheses make a group. A group lets you read part of the match, or repeat a part. A named group, `(?<year>\d{4})`, can be read by name. In `Replace`, you use `$1` or `${year}` to put the group's text into the result.

<details>
<summary>Deeper answer</summary>

```csharp
var r = Regex.Replace("Ravi Kumar", @"(?<first>\w+) (?<last>\w+)", "${last}, ${first}"); // "Kumar, Ravi"
```

A **backreference** inside the pattern matches the same text again. For example, `(\w)\1` finds a doubled letter, like "ll" in "hello". Use `(?: )` when you only need grouping, not capturing. It is a little faster and keeps the group numbers clean.

</details>

**Follow-ups:**
- What is `Groups[0]`? (the whole match)
- Is `${name}` the same in JavaScript? (No. JavaScript uses `$<name>`.)

**Avoid saying:** "Groups are only for readability."

### Q6. How do you make regex fast in .NET?

**Say this first:** Build each `Regex` once and reuse it, for example in a static field. Do not create a new `Regex` in a loop. On .NET 7 and later, use `[GeneratedRegex]`, which writes the matching code at build time. On .NET Framework, `RegexOptions.Compiled` helps for patterns used very often.

<details>
<summary>Deeper answer</summary>

| Way | Startup cost | Match speed | Notes |
| --- | --- | --- | --- |
| Interpreted (default) | Low | Good | Fine for most code |
| `RegexOptions.Compiled` | High: builds IL at run time | Faster | Worth it for hot paths in long-running apps |
| `[GeneratedRegex]` (.NET 7+) | None at run time | Fastest | Pattern must be a constant. Works with Native AOT |

Static methods like `Regex.IsMatch(text, pattern)` keep a small cache of recent patterns. Its default size is 15. With many different patterns, the cache misses, so keep your own instances.

</details>

**Follow-ups:**
- Why does `Compiled` slow down startup? (It generates code when the object is created.)

**Avoid saying:** "Always use RegexOptions.Compiled." For patterns used once, it costs more than it saves.

### Q7. What is ReDoS, and how do you prevent it?

**Say this first:** ReDoS means Regular expression Denial of Service. A badly written pattern, like `^(a+)+$`, can backtrack for a very long time on some inputs. One request can keep a CPU core busy for seconds or minutes. Prevent it with match timeouts, simple patterns and, on .NET 7 and later, `RegexOptions.NonBacktracking`.

<details>
<summary>Deeper answer</summary>

Nested quantifiers like `(a+)+` or `(\w+)*` are the usual cause. On a long input that almost matches, the engine tries a huge number of ways to split the text. Steps to stay safe:

1. Pass a timeout: `new Regex(pattern, options, TimeSpan.FromSeconds(1))`. A slow match throws `RegexMatchTimeoutException`.
2. Avoid nested quantifiers. Make the parts not overlap.
3. Limit input length before you run the regex.
4. Use `NonBacktracking` for patterns that run on user input. It cannot backtrack, but it does not support every feature, like lookarounds and backreferences.
5. Never build a pattern from user text without `Regex.Escape`.

</details>

**Follow-ups:**
- What is the default match timeout? (None. It runs until done unless you set one.)
- What does `Regex.Escape` do? (It makes special characters like `.` and `*` literal.)

**Avoid saying:** "Regex is always fast because it is one line."

### Q8. Should you validate email addresses with a regex?

**Say this first:** Only with a simple regex, as a first check, like "something@something.something". The full email rules are very complex. The real check is sending a confirmation email. In .NET, `[EmailAddress]` or `MailAddress.TryCreate` on .NET 5 and later is a reasonable check.

<details>
<summary>Deeper answer</summary>

A simple pattern: `^[^@\s]+@[^@\s]+\.[^@\s]+$`. It means: no spaces, one `@`, and a dot after the `@`. Long "perfect" email regexes reject real addresses and are hard to maintain. In Angular, use `Validators.email` on the client. Always validate again on the server, because client checks can be skipped.

</details>

**Follow-ups:**
- Why validate on the server if Angular already validates? (Anyone can call the API directly.)

**Avoid saying:** "I copied a 500-character regex from the internet." It is unreadable and may still be wrong.

### Q9. What is a lookahead? Write a password rule with it.

**Say this first:** A lookahead checks that something follows, without using up any text. `(?=...)` means "this must come next", and `(?!...)` means "this must not come next". For a password rule, I use one lookahead for each rule, then a length check.

<details>
<summary>Deeper answer</summary>

```text
^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[^A-Za-z0-9]).{8,}$
```

Each `(?=.*X)` checks, from the start, that X appears somewhere. Then `.{8,}` checks the length. So "Pass@1234" passes, and "password1" fails, because it has no capital letter and no symbol. **Lookbehind** works the other way: `(?<=₹)\d+` finds digits that come after the ₹ sign. In practice, separate checks in C# give clearer error messages, like "Add a capital letter". Many teams use ASP.NET Identity password options instead.

</details>

**Follow-ups:**
- How would you show which rule failed? (Check each rule separately in code.)

**Avoid saying:** "Lookahead moves the match forward." It checks without moving.

## Mistakes in real projects

1. **No `^` and `$`.** `[0-9]{6}` also matches inside "12345678". Fix: anchor the pattern, and use `\z` for a strict end.
2. **`\d` for Indian forms.** It accepts Devanagari and other Unicode digits. Fix: use `[0-9]`, or `RegexOptions.ECMAScript`.
3. **`new Regex(...)` inside a loop or on every request.** It wastes CPU. Fix: a static readonly field, or `[GeneratedRegex]`.
4. **No timeout on user input.** One bad string ties up a CPU core. Fix: pass a timeout and limit input length.
5. **Forgetting `@` in the C# string.** `"\d"` is an error, and `"\\d"` is hard to read. Fix: use verbatim strings, `@"\d"`.

## Compare with

| | Regex | String methods (`Contains`, `StartsWith`, `Split`) | A parser or validator (`int.TryParse`, `MailAddress`, JSON or HTML parser) |
| --- | --- | --- | --- |
| Good for | Text shapes: mobile, PAN, codes | Fixed text checks | Structured formats and real values |
| Readability | Hard for long patterns | Easy | Easy |
| Speed | Good, if reused | Fastest | Good |
| Risk | ReDoS, wrong anchors | Few | Few |

## Where I used this

- Which form fields did you validate with regex: mobile, PAN, GST, PIN? Did you check on both Angular and the API?
- Did you ever mask phone numbers, emails or card numbers in logs? How?
- Did a regex bug ever let bad data through, for example a missing `^` or `$`?
- Did you ever see a regex slow down a request? What did you change?

## Remember this

- Anchor it: `^...$`, or `\z` for a strict end in .NET.
- In .NET, `\d` matches any Unicode digit. Use `[0-9]` for Indian forms.
- Reuse `Regex` objects. On .NET 7+, use `[GeneratedRegex]`.
- Greedy `.+` takes the most; lazy `.+?` takes the least.
- Set a timeout for user input. Watch out for nested quantifiers like `(a+)+`.
