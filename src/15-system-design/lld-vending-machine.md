# LLD: vending machine

> Type: D · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-23

Design the software for a machine that takes money and gives out snacks. Interviewers like it because the machine behaves differently in each state.

## Ask first

- Which payments: coins and notes only, or also UPI and cards?
- Must the machine give change?
- Can the user cancel and get money back?
- What happens when an item is sold out?
- Is there a service mode for refilling?

## The key decision

**Model the states, and allow each action only in the right state.** The machine is idle, or taking money, or giving out an item. Pressing "buy" with no money must not work.

A **state machine** is a fixed set of states with rules for moving between them.

## Big picture diagram

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Collecting: insert money
    Collecting --> Collecting: insert more
    Collecting --> Idle: cancel, refund
    Collecting --> Dispensing: select item, enough money
    Dispensing --> Idle: item and change given
```

## Choices and trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Enum with `if` checks | Short and easy to read | Grows messy with many states |
| State pattern, one class per state | Each state's rules are in one place | More classes |
| Change by greedy method | Simple | Can fail with odd coin values or low stock |

For three states, an enum is enough. Say that you would move to the State pattern when rules grow.

## Deep dive

Money is kept in whole paise or rupees as an `int`, never `double`.

```csharp
public enum MachineState { Idle, Collecting, Dispensing }

public class Item
{
    public string Code { get; set; }
    public int Price { get; set; }   // rupees
    public int Stock { get; set; }
}

public class VendingMachine
{
    private readonly Dictionary<string, Item> _items;
    private readonly object _gate = new object();

    public MachineState State { get; private set; } = MachineState.Idle;
    public int Balance { get; private set; }

    public VendingMachine(IEnumerable<Item> items) => _items = items.ToDictionary(i => i.Code);

    public void Insert(int amount)
    {
        lock (_gate)
        {
            if (amount <= 0) throw new ArgumentOutOfRangeException(nameof(amount));
            if (State == MachineState.Dispensing) throw new InvalidOperationException("Please wait");
            Balance += amount;
            State = MachineState.Collecting;
        }
    }

    // Returns the change to give back.
    public int Buy(string code)
    {
        lock (_gate)
        {
            if (State != MachineState.Collecting) throw new InvalidOperationException("Insert money first");
            if (!_items.TryGetValue(code, out var item)) throw new ArgumentException("Unknown code");
            if (item.Stock == 0) throw new InvalidOperationException("Sold out");
            if (Balance < item.Price) throw new InvalidOperationException("Not enough money");

            State = MachineState.Dispensing;
            item.Stock--;
            var change = Balance - item.Price;
            Balance = 0;
            State = MachineState.Idle;
            return change;
        }
    }

    public int Cancel()
    {
        lock (_gate)
        {
            var refund = Balance;
            Balance = 0;
            State = MachineState.Idle;
            return refund;
        }
    }
}
```

Every failed check throws before anything changes. So the user keeps the balance and can pick another item.

### Giving change in coins

```csharp
// coins maps value to the number available. Returns null when exact change is not possible.
public static List<int> MakeChange(int amount, IDictionary<int, int> coins)
{
    var result = new List<int>();
    foreach (var value in coins.Keys.OrderByDescending(v => v))
    {
        var available = coins[value];
        while (amount >= value && available > 0)
        {
            amount -= value;
            available--;
            result.Add(value);
        }
    }
    return amount == 0 ? result : null;
}
```

This takes the biggest coin first. It does not remove the coins from the stock. The caller does that only after the sale succeeds.

The greedy method can miss a valid answer. With one 5 and three 2s, change for 6 is three 2s. Greedy takes the 5 first and then fails. Dynamic programming or backtracking finds it.

## What can fail

- **Item stuck:** a sensor reports no drop, so refund and mark the slot.
- **No change available:** refuse the sale before taking the item, and ask for exact money.
- **Power cut:** save the balance and state, and refund on restart.
- **Card payment succeeds but no drop:** reverse the payment and record it.

## Good vs average answer

| Average | Good |
|---|---|
| One method with many flags | Clear states and allowed actions |
| Ignores sold out and low money | Checks first, changes nothing on failure |
| `double` for money | Whole numbers or `decimal` |
| Assumes change always works | Handles no exact change |

## Interview questions

### Q1. What are the main classes?

**Say this first:** The machine, the item with its stock, a payment part and the state. Change giving can be its own class.

<details>
<summary>Deeper answer</summary>

Keep hardware behind interfaces, such as a dispenser and a coin unit. Tests then use fakes.

</details>

**Follow-ups:**
- Where would UPI payment fit?

### Q2. When do you use the State pattern?

**Say this first:** When many actions behave differently in each state. Each state becomes a class with the same interface.

<details>
<summary>Deeper answer</summary>

The machine passes each action to its current state object. Adding a maintenance state then adds a class instead of more `if` checks.

</details>

**Follow-ups:**
- How is it different from the Strategy pattern?

**Avoid saying:** "Always use the State pattern." For two or three states an enum is clearer.

### Q3. Two people use the machine at once. Can that happen?

**Say this first:** On a real machine one person uses it at a time, but hardware events can arrive on other threads.

<details>
<summary>Deeper answer</summary>

One lock around each action keeps the balance and stock correct. Another choice is one queue that a single loop reads.

</details>

**Follow-ups:**
- What if payment confirmation arrives late?

### Q4. How would you test it?

**Say this first:** Test each rule: not enough money, sold out, cancel and correct change.

<details>
<summary>Deeper answer</summary>

Check that a failed purchase leaves the balance and stock unchanged. Put time and hardware behind interfaces.

</details>

**Follow-ups:**
- Which test would catch a wrong state after cancel?

## Common mistakes

- Reducing stock before checking the money.
- Forgetting to reset the state after cancel.
- Using `double` for money.
- One class that handles hardware, rules and payments.

## Remember this

- Name the states first.
- Check everything, then change.
- Money is never `double`.
- Greedy change can fail; say so.
