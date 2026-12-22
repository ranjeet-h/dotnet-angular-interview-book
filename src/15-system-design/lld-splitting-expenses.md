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

## Remember this

- Money is never `double`.
- Balance equals paid minus share.
- Split types go behind an interface.
- Give leftover paise to someone.
- Greedy settling is good, not perfect.
