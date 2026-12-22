# LLD: elevator

> Type: D · Level: Senior · Asked in: backend, full stack · Checked on: 2026-12-22

Design the control of lifts in a building.

## Ask first

- How many lifts and floors?
- Are there outside buttons for up and down?
- Is there a weight limit?
- Do we need emergency stop or maintenance mode?
- What should be best: short waiting time, or less travel?

## The key decision

Separate the lift from the **scheduler**. The lift moves and stops. The scheduler picks which lift answers a call.

A lift keeps going in one direction while there are stops ahead. Then it turns. This is called the **LOOK** method.

## Big picture diagram

```mermaid
classDiagram
    Building --> Controller
    Controller --> "many" Elevator
    Controller --> IScheduler
    IScheduler <|.. NearestCarScheduler
```

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Up
    Idle --> Down
    Up --> Idle
    Down --> Idle
```

## Choices and trade-offs

| Method | Good | Bad |
|---|---|---|
| First come, first served | Easy | Lots of wasted travel |
| Nearest lift | Quick replies | Some floors wait long |
| LOOK direction sweep | Little waste | Needs more state |

## Deep dive

Store up and down stops in sorted sets. A sorted set keeps each floor once.

```csharp
public enum Direction { Idle, Up, Down }

public class Elevator
{
    private readonly SortedSet<int> _stops = new();
    public int Id { get; init; }
    public int Floor { get; private set; }
    public Direction Direction { get; private set; } = Direction.Idle;

    public void AddStop(int floor)
    {
        if (floor != Floor) _stops.Add(floor);
    }

    // Moves one floor. Returns true if it stopped here.
    public bool Step()
    {
        if (_stops.Count == 0) { Direction = Direction.Idle; return false; }

        var anyAbove = _stops.Max > Floor;
        var anyBelow = _stops.Min < Floor;

        if (Direction == Direction.Up && !anyAbove) Direction = Direction.Down;
        else if (Direction == Direction.Down && !anyBelow) Direction = Direction.Up;
        else if (Direction == Direction.Idle)
            Direction = anyAbove ? Direction.Up : Direction.Down;

        Floor += Direction == Direction.Up ? 1 : -1;
        return _stops.Remove(Floor);
    }
}
```

The scheduler scores each lift for a call.

```csharp
public interface IScheduler
{
    Elevator Pick(IReadOnlyList<Elevator> lifts, int floor, Direction wanted);
}

public class NearestCarScheduler : IScheduler
{
    public Elevator Pick(IReadOnlyList<Elevator> lifts, int floor, Direction wanted) =>
        lifts.OrderBy(e => Cost(e, floor, wanted)).First();

    private static int Cost(Elevator e, int floor, Direction wanted)
    {
        var distance = Math.Abs(e.Floor - floor);
        var onTheWay = e.Direction == Direction.Idle ||
            (e.Direction == wanted &&
             ((wanted == Direction.Up && e.Floor <= floor) ||
              (wanted == Direction.Down && e.Floor >= floor)));
        return onTheWay ? distance : distance + 100; // large penalty
    }
}
```

Say its limit: this simple model stops at a floor without checking the call's direction.

In a real system, calls arrive on other threads. Put them in a thread-safe queue that one control loop reads.

## What can fail

- **Overweight:** do not move, and sound an alert.
- **Door blocked:** reopen and wait.
- **One lift broken:** remove it from scheduling and reassign its calls.
- **Fire alarm:** go to the ground floor and open doors.
- **A floor waits too long:** raise its priority with waiting time.

## Good vs average answer

| Average | Good |
|---|---|
| One class does everything | Lift and scheduler are separate |
| Only one lift | Handles several |
| No states | Clear direction states |
| No failures | Names door, weight and fire cases |

## Remember this

- Lift moves. Scheduler chooses.
- Keep direction until no stops remain ahead.
- Put the choosing rule behind an interface.
- State the limits of your simple model.
