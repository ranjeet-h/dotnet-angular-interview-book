# Design a URL shortener

> Type: D · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

A URL shortener turns a long web address into a short one. Opening the short one sends you to the long one.

## Ask first

- How many new links per day, and how many clicks?
- Can a user pick their own short name?
- Do links expire?
- Do you need click counts?
- Must users log in to create links?

Assume 1 million new links a day and 100 clicks per link. That is about 12 writes and 1,200 reads per second on average. Reads are far more than writes. Over 5 years you store about 1.8 billion links.

## The key decision

How do you make a short code that never repeats?

| Way | Good | Bad |
|---|---|---|
| Database id, written in base62 | Simple, never repeats | Codes are easy to guess |
| Random 7 characters | Hard to guess | Must handle a rare clash |
| Hash of the long URL | Same input, same code | Cut hashes can clash |

**Base62** uses `a-z`, `A-Z` and `0-9`. Seven characters give about 3.5 trillion codes.

Pick random codes with a unique index. A clash is very rare, and the insert tries again.

## Big picture diagram

```mermaid
flowchart LR
    U[User] --> FD[Front Door]
    FD --> API[ASP.NET Core API]
    API --> R[(Redis: code to URL)]
    API --> DB[(SQL Server: links)]
    API --> Q[[Service Bus: click events]]
    Q --> W[Worker]
    W --> S[(Click counts)]
```

Create flow: validate the URL, make a code, save it, return the short link. Click flow: look in Redis, then the database, then redirect.

## Choices and trade-offs

- **301 or 302:** a 301 means "moved for good", and browsers cache it. You lose later click counts. A 302 comes to you every time. Choose 302 if you count clicks.
- **SQL Server or a key-value store:** the access is one key to one value. SQL Server is fine at this size with a good index. A key-value store helps at far larger scale.
- **Count in the request or later:** counting in the request slows the redirect. Send an event and count later.

## Deep dive

The table:

```sql
CREATE TABLE Links (
    Code      varchar(10) COLLATE Latin1_General_BIN2 NOT NULL PRIMARY KEY,
    LongUrl   nvarchar(2048) NOT NULL,
    CreatedAt datetime2 NOT NULL DEFAULT SYSUTCDATETIME(),
    ExpiresAt datetime2 NULL
);
```

The `BIN2` collation matters. Many default collations treat `abc` and `ABC` as the same text.

The code generator and redirect:

```csharp
const string Alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

// .NET Core 3.0 and later: secure random numbers
static string NewCode(int length = 7) =>
    string.Create(length, 0, (chars, _) =>
    {
        for (var i = 0; i < chars.Length; i++)
            chars[i] = Alphabet[RandomNumberGenerator.GetInt32(Alphabet.Length)];
    });

app.MapGet("/{code}", async (string code, ILinkStore store) =>
{
    var url = await store.FindAsync(code); // cache first, then database
    return url is null ? Results.NotFound() : Results.Redirect(url); // 302
});
```

When the insert fails on the primary key, make a new code and retry a few times.

Cache popular codes with an expiry. Also cache "not found" for a short time. This stops repeated misses from reaching the database.

## What can fail

- **Redis is down:** read the database. Keep a short timeout.
- **A very popular link:** it is in the cache, so one row is safe.
- **Bad links:** people hide harmful sites. Check against a block list, and allow reporting.
- **Abuse:** limit how many links one user or IP can create.
- **Wrong input:** accept only `http` and `https`.
- **Queue delay:** counts are late, but redirects still work.

## Good vs average answer

| Average | Good |
|---|---|
| "Use a GUID" | Explains short code length and space |
| Ignores reads | Says reads dominate, so caches |
| Always 301 | Explains 301 against 302 |
| No abuse plan | Adds limits and link checks |

## Remember this

- Read-heavy system: cache first.
- 7 base62 characters give about 3.5 trillion codes.
- A unique key handles rare clashes.
- Use 302 if you need click counts.
- Codes are case-sensitive, so set the collation.
