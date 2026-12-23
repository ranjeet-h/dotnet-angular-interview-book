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

### Storage estimate

Example: 1 million links a day, about 500 bytes each, is 0.5 GB a day. Five years is about 900 GB. That is large but fine for Azure SQL with a suitable tier. If 20% of links get 80% of clicks, a small cache serves most reads.

### API

| Call | Input | Reply |
|---|---|---|
| `POST /api/links` | long URL, optional alias and expiry | `201` with short URL |
| `GET /{code}` | none | `302` to the long URL, or `404` / `410` |
| `GET /api/links/{code}/stats` | none | click counts, owner only |

### Validating input and custom names

```csharp
static bool IsAllowed(string input) =>
    Uri.TryCreate(input, UriKind.Absolute, out var uri) &&
    (uri.Scheme == Uri.UriSchemeHttp || uri.Scheme == Uri.UriSchemeHttps) &&
    input.Length <= 2048;
```

A custom alias uses the same table and primary key. A clash returns `409 Conflict`. Reserve words such as `api` and `admin`.

### Cache-aside for redirects

```csharp
public async Task<string?> FindAsync(string code)
{
    var cached = await _cache.GetStringAsync($"link:{code}");
    if (cached is not null) return cached == "" ? null : cached;   // "" means not found

    var link = await _db.Links.AsNoTracking().SingleOrDefaultAsync(l => l.Code == code);
    var url = link is null || link.ExpiresAt < DateTime.UtcNow ? "" : link.LongUrl;

    await _cache.SetStringAsync($"link:{code}", url, new DistributedCacheEntryOptions
    {
        AbsoluteExpirationRelativeToNow = TimeSpan.FromMinutes(url == "" ? 1 : 60)
    });
    return url == "" ? null : url;
}
```

The cache entry must not live past the link's own expiry. Shorten it when the link is near its end.

### Counting clicks without slowing redirects

Publish a small event: code, time and referrer. Send it to Azure Event Hubs or a queue. A worker adds them up per code and minute. Losing a few counts is usually fine. Say that trade-off.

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

## Interview questions

### Q1. How do you generate the short code?

**Say this first:** A random base62 string with a unique index, retrying on a clash.

<details>
<summary>Deeper answer</summary>

Database ids in base62 are also fine when guessing does not matter. A pre-made pool of codes is another option for very high write rates.

</details>

**Follow-ups:**
- How likely is a clash?

### Q2. 301 or 302?

**Say this first:** 302 if I want to count clicks or change the target. 301 if it is permanent and caching helps.

<details>
<summary>Deeper answer</summary>

Browsers may keep a 301 for a long time. A wrong 301 is hard to undo.

</details>

**Follow-ups:**
- What status for an expired link?

### Q3. How do you make reads fast?

**Say this first:** An index on the code, then Redis for popular codes, and more API instances.

<details>
<summary>Deeper answer</summary>

The API holds no state, so it scales out. A global service such as Azure Front Door can sit in front.

</details>

**Follow-ups:**
- What if the cache is cold?

### Q4. What if two servers pick the same code?

**Say this first:** The primary key rejects one insert, and that server makes a new code.

<details>
<summary>Deeper answer</summary>

Checking "does it exist" before inserting is not enough. Another server can insert between the check and the insert.

</details>

**Follow-ups:**
- Which error do you catch?

**Avoid saying:** "I check first, so there is no race."

### Q5. How would you shard it?

**Say this first:** By the code, because every read has the code.

<details>
<summary>Deeper answer</summary>

Sharding means splitting rows across databases. A hash of the code picks the database. "My links" then needs a second lookup table by user.

</details>

**Follow-ups:**
- Do you need sharding at this size?

### Q6. How do you stop abuse?

**Say this first:** Rate limits, login for bulk use, a block list and a way to report links.

<details>
<summary>Deeper answer</summary>

Disable a bad link without deleting it, and clear its cache entry at once.

</details>

**Follow-ups:**
- Why are random codes safer than sequential ones?

### Q7. A product owner wants one short code per long URL. What changes?

**Say this first:** Look up the URL first, using a hash column with a unique index.

<details>
<summary>Deeper answer</summary>

A 2,048 character URL is too wide for an index key. Store a SHA-256 hash of the normalised URL and index that. Decide whether two users share a code, because that affects click counts and deletion.

</details>

**Follow-ups:**
- What does normalising a URL mean here?

## Common mistakes

- Using a case-insensitive collation, so two codes clash.
- Writing a click row inside the redirect request.
- Accepting `javascript:` links.
- Forgetting to expire the cached copy of a disabled link.

## Remember this

- Read-heavy system: cache first.
- 7 base62 characters give about 3.5 trillion codes.
- A unique key handles rare clashes.
- Use 302 if you need click counts.
- Codes are case-sensitive, so set the collation.
