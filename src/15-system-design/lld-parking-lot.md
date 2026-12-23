# LLD: parking lot

> Type: D · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

**LLD** means low level design: classes, their duties and how they work together. You write C# class code.

## Ask first

- Which vehicle types: bike, car, truck?
- Many floors? Many entry and exit gates?
- How is the fee worked out?
- Does a small vehicle fit in a bigger spot?
- Which payment methods?
- Is this one program in memory, or with a database?

## The key decision

Keep the things that change behind interfaces. Fee rules and spot choice change often. The ticket and spot classes change less.

## Big picture diagram

```mermaid
classDiagram
    ParkingLot "1" --> "many" ParkingSpot
    ParkingLot --> IFeeCalculator
    ParkingLot --> ISpotFinder
    ParkingLot --> "many" Ticket
    Ticket --> ParkingSpot
    Ticket --> Vehicle
```

## Choices and trade-offs

- **Vehicle as subclasses or an enum:** an enum is enough if types differ only in size. Use subclasses when behaviour differs.
- **One lock or many:** one lock is simple and fine here. Many locks add speed and risk.
- **Singleton lot:** tempting, but hard to test. Create one and pass it in.

## Deep dive

```csharp
public enum VehicleType { Bike = 1, Car = 2, Truck = 3 } // value = size

public record Vehicle(string Number, VehicleType Type);

public class ParkingSpot
{
    public int Id { get; init; }
    public VehicleType Size { get; init; }
    public Vehicle? Parked { get; private set; }
    public bool IsFree => Parked is null;
    public bool Fits(Vehicle v) => IsFree && v.Type <= Size;
    public void Park(Vehicle v) => Parked = v;
    public void Free() => Parked = null;
}

public record Ticket(Guid Id, Vehicle Vehicle, ParkingSpot Spot, DateTimeOffset In);
```

Strategies for the parts that change:

```csharp
public interface ISpotFinder
{
    ParkingSpot? Find(IEnumerable<ParkingSpot> spots, Vehicle v);
}

public class SmallestFitFinder : ISpotFinder
{
    public ParkingSpot? Find(IEnumerable<ParkingSpot> spots, Vehicle v) =>
        spots.Where(s => s.Fits(v)).OrderBy(s => s.Size).ThenBy(s => s.Id).FirstOrDefault();
}

public interface IFeeCalculator
{
    decimal Fee(VehicleType type, TimeSpan parked);
}

public class HourlyFee : IFeeCalculator
{
    public decimal Fee(VehicleType type, TimeSpan parked)
    {
        var hours = (int)Math.Ceiling(parked.TotalHours);
        var rate = type switch { VehicleType.Bike => 10m, VehicleType.Car => 30m, _ => 60m };
        return Math.Max(1, hours) * rate;
    }
}
```

The lot ties them together.

```csharp
public class ParkingLot
{
    private readonly object _gate = new();
    private readonly List<ParkingSpot> _spots;
    private readonly ISpotFinder _finder;
    private readonly IFeeCalculator _fees;
    private readonly Dictionary<Guid, Ticket> _open = new();

    public ParkingLot(IEnumerable<ParkingSpot> spots, ISpotFinder finder, IFeeCalculator fees)
        => (_spots, _finder, _fees) = (spots.ToList(), finder, fees);

    public Ticket? Enter(Vehicle v, DateTimeOffset now)
    {
        lock (_gate) // two gates must not take the same spot
        {
            var spot = _finder.Find(_spots, v);
            if (spot is null) return null;
            spot.Park(v);
            var ticket = new Ticket(Guid.NewGuid(), v, spot, now);
            _open[ticket.Id] = ticket;
            return ticket;
        }
    }

    public decimal Exit(Guid ticketId, DateTimeOffset now)
    {
        lock (_gate)
        {
            if (!_open.Remove(ticketId, out var t)) // .NET Core 2.0 and later
                throw new InvalidOperationException("Unknown ticket");
            t.Spot.Free();
            return _fees.Fee(t.Vehicle.Type, now - t.In);
        }
    }
}
```

Time is passed in, so tests can control it.

### Walk through one car

1. A car reaches gate 1. `Enter` takes the lock.
2. The finder picks the smallest free spot that fits.
3. The spot is marked taken and a ticket is returned.
4. After 2 hours 10 minutes, `Exit` finds the ticket.
5. Hours round up to 3. At 30 an hour, the fee is 90.

The rates are example values.

### Rejecting a second entry

```csharp
private readonly HashSet<string> _inside = new(StringComparer.OrdinalIgnoreCase);

public Ticket? EnterOnce(Vehicle v, DateTimeOffset now)
{
    lock (_gate)
    {
        if (_inside.Contains(v.Number))
            throw new InvalidOperationException("Vehicle is already inside");

        var ticket = Enter(v, now);           // the same thread may take the lock again
        if (ticket is not null) _inside.Add(v.Number);
        return ticket;
    }
}
```

Remove the number in `Exit`.

### Paying before the spot is freed

```csharp
public enum TicketStatus { Open, Paid, Closed }

public interface IPaymentMethod
{
    Task<bool> PayAsync(Guid ticketId, decimal amount);
}
```

Compute the fee, call the payment method outside the lock, then close the ticket inside it. Never hold a lock while waiting for a card machine. `await` is not allowed inside `lock`.

### Several floors and a display

```csharp
public int FreeCount(VehicleType size)
{
    lock (_gate) { return _spots.Count(s => s.IsFree && s.Size == size); }
}
```

For many floors, keep free spots per size in a queue or sorted set. Then finding one does not scan the whole list.

### With many gates on different servers

```sql
-- Take one free spot and skip those other gates are taking right now.
UPDATE TOP (1) Spots WITH (UPDLOCK, READPAST, ROWLOCK)
SET VehicleNumber = @number
OUTPUT inserted.Id
WHERE Size >= @size AND VehicleNumber IS NULL;
```

This picks any fitting spot. If the smallest must come first, select it in a CTE with `ORDER BY` and update that.

### Testing

```csharp
[Fact]
public void Ninety_minutes_is_charged_as_two_hours()
{
    var fee = new HourlyFee().Fee(VehicleType.Car, TimeSpan.FromMinutes(90));
    Assert.Equal(60m, fee);
}
```

## What can fail

- **Lot full:** return `null` and show a clear message.
- **Lost ticket:** find it by vehicle number and charge a set fee.
- **Same vehicle enters twice:** check open tickets by number.
- **Payment fails:** free the spot only after payment, in a real system.
- **Many servers:** a lock no longer helps. Use a conditional database update.

## Good vs average answer

| Average | Good |
|---|---|
| One huge class | Small classes with one duty |
| `if` chains for fees | A fee interface |
| Ignores two gates | Locks the allocation |
| Uses `DateTime.Now` inside | Passes time in |

## Interview questions

### Q1. What are the main classes and interfaces?

**Say this first:** Vehicle, spot, ticket and lot, with interfaces for finding a spot and for fees.

<details>
<summary>Deeper answer</summary>

Gates call the lot. Payment sits behind its own interface.

</details>

**Follow-ups:**
- Why is `Ticket` a record?

### Q2. Which design patterns did you use?

**Say this first:** Strategy for fees and spot choice. I add others only when they solve a problem.

<details>
<summary>Deeper answer</summary>

A factory could build spots from a config. A singleton lot makes tests share state, so I pass the lot in.

</details>

**Follow-ups:**
- What is wrong with a singleton here?

### Q3. How do you stop two cars getting one spot?

**Say this first:** One lock around find and park, or a conditional database update.

<details>
<summary>Deeper answer</summary>

Find and mark must be one step. A lock works only inside one process.

</details>

**Follow-ups:**
- What does `READPAST` do?

**Avoid saying:** "I check `IsFree` first, so it is safe."

### Q4. How do you add weekend pricing?

**Say this first:** A new fee calculator that looks at the entry and exit times.

<details>
<summary>Deeper answer</summary>

The interface may need the times, not only the duration. Say you would change it to take both.

</details>

**Follow-ups:**
- What about a stay that spans Friday night and Saturday?

### Q5. How do you add electric charging spots?

**Say this first:** A flag or feature on the spot, and a finder that looks for it.

<details>
<summary>Deeper answer</summary>

Avoid a new subclass for every mix of features. Composition copes better: a spot has features.

</details>

**Follow-ups:**
- How is charging billed?

### Q6. The program restarts. What happens to open tickets?

**Say this first:** In memory they are lost, so a real system stores them in a database.

<details>
<summary>Deeper answer</summary>

Say the scope of the exercise. Then offer a repository interface, so storage can change.

</details>

**Follow-ups:**
- What would the tables be?

### Q7. A truck needs two adjacent car spots. How does the design change?

**Say this first:** A ticket holds a list of spots, and the finder returns a group.

<details>
<summary>Deeper answer</summary>

Each spot needs a position, so the finder can check that two are neighbours. Taking them must be one step under the same lock. The interface changes from one spot to a list.

</details>

**Follow-ups:**
- What would you change first in the code?

## Common mistakes

- A class for every car brand or colour.
- Calling `DateTime.Now` inside the fee rule.
- Using `double` for money.
- One `ParkingLot` class that also prints, pays and calculates.

## Remember this

- Nouns become classes. Changing rules become interfaces.
- Protect shared state.
- Pass time in for tests.
- Start small, then name extensions.
