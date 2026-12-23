# LLD: splitting expenses

> Type: D · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

Design an app like Splitwise. Friends add shared expenses, and the app shows who owes whom.

## Ask first

- Which split types: equal, exact amounts, percentage?
- Groups, or only pairs?
- One currency or many?
- Should the app reduce the number of payments?
- Can expenses be edited or deleted?

## The key decision

Store each expense and its shares. Work out balances from them. A balance is what you paid minus your share.

Never use `float` or `double` for money. Use `decimal`, or whole paise in a `long`.

## Big picture diagram

```mermaid
classDiagram
    Group "1" --> "many" User
    Group "1" --> "many" Expense
    Expense --> "many" Share
    Expense --> ISplitStrategy
    Share --> User
```

## Choices and trade-offs

- **Calculate balances or store them:** calculating is always correct. Storing is faster but can drift.
- **Edit or reverse:** adding a reversal keeps history. Editing is simpler.
- **Reduce payments:** fewer transfers is friendly. People may then pay someone they never shared with.

## Deep dive

```csharp
public record Share(int UserId, long Paise);

public interface ISplitStrategy
{
    IReadOnlyList<Share> Split(long total, IReadOnlyList<int> users);
}

public class EqualSplit : ISplitStrategy
{
    public IReadOnlyList<Share> Split(long total, IReadOnlyList<int> users)
    {
        if (users.Count == 0) throw new ArgumentException("No users");
        var each = total / users.Count;
        var extra = total % users.Count; // leftover paise
        return users.Select((u, i) => new Share(u, each + (i < extra ? 1 : 0))).ToList();
    }
}
```

For ₹100 among three people, this gives 3,334, 3,333 and 3,333 paise. The total stays exact.

```csharp
public record Expense(int PaidBy, long Total, IReadOnlyList<Share> Shares);

public static Dictionary<int, long> Balances(IEnumerable<Expense> expenses)
{
    var net = new Dictionary<int, long>();
    void Add(int user, long amount) =>
        net[user] = net.GetValueOrDefault(user) + amount; // .NET Core 2.0 and later

    foreach (var e in expenses)
    {
        Add(e.PaidBy, e.Total);
        foreach (var s in e.Shares) Add(s.UserId, -s.Paise);
    }
    return net; // positive: others owe you
}
```

To reduce payments, match the biggest debtor with the biggest creditor each time.

```csharp
public static List<(int From, int To, long Paise)> Settle(Dictionary<int, long> net)
{
    var balance = new Dictionary<int, long>(net);
    var result = new List<(int, int, long)>();
    while (balance.Values.Any(v => v != 0))
    {
        var debtor = balance.MinBy(p => p.Value);   // .NET 6 and later
        var creditor = balance.MaxBy(p => p.Value);
        var amount = Math.Min(-debtor.Value, creditor.Value);
        result.Add((debtor.Key, creditor.Key, amount));
        balance[debtor.Key] += amount;
        balance[creditor.Key] -= amount;
    }
    return result;
}
```

This needs at most one payment less than the number of people. It is good, but not always the smallest possible number.

### More split types

```csharp
public static IReadOnlyList<Share> ExactSplit(long total, IReadOnlyList<Share> shares)
{
    if (shares.Sum(s => s.Paise) != total)
        throw new ArgumentException("Shares must add up to the total");
    return shares;
}

// Percent in basis points: 2500 means 25%. They must add to 10000.
public static IReadOnlyList<Share> PercentSplit(long total,
    IReadOnlyList<(int UserId, int Points)> parts)
{
    if (parts.Sum(p => p.Points) != 10_000)
        throw new ArgumentException("Percentages must add up to 100");

    var shares = parts.Select(p => new Share(p.UserId, total * p.Points / 10_000)).ToList();
    var left = total - shares.Sum(s => s.Paise);          // rounding leftover
    for (var i = 0; i < left; i++)
        shares[i] = shares[i] with { Paise = shares[i].Paise + 1 };
    return shares;
}
```

Whole numbers avoid rounding surprises.

### A worked example

Asha pays ₹900 for Asha, Ben and Chen. Then Ben pays ₹300 for all three.

| Person | Paid | Share | Net |
|---|---|---|---|
| Asha | 900 | 400 | +500 |
| Ben | 300 | 400 | -100 |
| Chen | 0 | 400 | -400 |

The nets add to zero. Settling: Chen pays Asha 400, then Ben pays Asha 100. Two payments.

### Tables

```sql
CREATE TABLE Expenses (
    Id        bigint IDENTITY PRIMARY KEY,
    GroupId   int NOT NULL,
    PaidBy    int NOT NULL,
    Paise     bigint NOT NULL CHECK (Paise > 0),
    RequestId uniqueidentifier NOT NULL UNIQUE
);
CREATE TABLE ExpenseShares (
    ExpenseId bigint NOT NULL REFERENCES Expenses(Id),
    UserId    int NOT NULL,
    Paise     bigint NOT NULL,
    CONSTRAINT PK_ExpenseShares PRIMARY KEY (ExpenseId, UserId)
);
```

Save an expense and its shares in one transaction. A settlement is a row too, a payment from one user to another.

### Cost of the settle method

With `n` people, each loop scans all balances, so the worst case is about `n²` steps. Groups are small, so this is fine. Two heaps make it faster for very large sets. Finding the true minimum number of payments is a much harder problem.

### Guarding edits

```csharp
public class ExpenseRecord
{
    public long Id { get; set; }
    public long Paise { get; set; }

    [Timestamp]                           // SQL Server rowversion column
    public byte[] Version { get; set; } = Array.Empty<byte>();
}
```

EF then includes the old version in the `UPDATE`. A second editor gets `DbUpdateConcurrencyException`. Show the new values and ask them to save again.

## What can fail

- **Shares do not add up:** reject the expense.
- **Percentages not equal to 100:** reject it.
- **Two edits at once:** use a version number.
- **Double submit:** send a unique request id.
- **Many currencies:** keep each currency's balance separate, or store the rate used.

## Good vs average answer

| Average | Good |
|---|---|
| Uses `double` | Uses paise or `decimal` |
| Loses the leftover paisa | Shares it out |
| `if` per split type | A split interface |
| Claims the fewest payments | States the limit of the greedy method |

## Interview questions

### Q1. How do you store money?

**Say this first:** `decimal`, or whole paise in a `long`. Never `float` or `double`.

<details>
<summary>Deeper answer</summary>

Binary floating types cannot hold 0.1 exactly. Small errors add up and totals stop matching.

</details>

**Follow-ups:**
- What SQL type would you use?

### Q2. How do you split 100 rupees among 3?

**Say this first:** Give 3,334 paise to one and 3,333 to the other two.

<details>
<summary>Deeper answer</summary>

Decide who gets the extra paisa by a fixed rule. The shares must add up to the total.

</details>

**Follow-ups:**
- Is it fair over many expenses?

### Q3. How are balances worked out?

**Say this first:** For each person, total paid minus total share.

<details>
<summary>Deeper answer</summary>

The sum of all balances is always zero. That is a useful test.

</details>

**Follow-ups:**
- How do settlements change it?

### Q4. How do you reduce the number of payments?

**Say this first:** Repeatedly match the biggest debtor with the biggest creditor.

<details>
<summary>Deeper answer</summary>

It gives at most `n - 1` payments. It is a greedy method, so not always the minimum.

</details>

**Follow-ups:**
- What is a greedy method?

**Avoid saying:** "This always gives the fewest payments."

### Q5. Someone edits an old expense. What happens?

**Say this first:** Balances are recalculated. Keep a history of who changed what.

<details>
<summary>Deeper answer</summary>

Adding a reversal and a new entry keeps a clear audit trail. Use a version number to catch two edits at once.

</details>

**Follow-ups:**
- What if it was already settled?

### Q6. How do you add a new split type?

**Say this first:** A new class for the split interface. The rest of the code does not change.

<details>
<summary>Deeper answer</summary>

Each type may need different input, such as weights. Let a small request object carry it.

</details>

**Follow-ups:**
- Which principle does this follow?

### Q7. A user leaves the group with a balance. What should happen?

**Say this first:** Block leaving until the balance is zero, or keep them as an inactive member.

<details>
<summary>Deeper answer</summary>

Never delete their expenses, because other balances depend on them. New expenses must not include an inactive member.

</details>

**Follow-ups:**
- How do you model inactive members?

## Common mistakes

- Storing only balances, so nobody can explain them.
- Losing paise to rounding.
- Mixing currencies in one total.
- No check that the payer and users belong to the group.

## Remember this

- Money is never `double`.
- Balance equals paid minus share.
- Split types go behind an interface.
- Give leftover paise to someone.
- Greedy settling is good, not perfect.
