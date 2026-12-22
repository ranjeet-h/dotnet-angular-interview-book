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

## Remember this

- Nouns become classes. Changing rules become interfaces.
- Protect shared state.
- Pass time in for tests.
- Start small, then name extensions.
