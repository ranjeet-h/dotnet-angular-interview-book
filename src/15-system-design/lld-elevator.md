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

### A trace of the sweep

The lift is at floor 3, going up. Stops are 5, 7 and 1.

| Step | Floor | Direction | Stops left |
|---|---|---|---|
| 2 | 5 | Up | 1, 7 |
| 4 | 7 | Up | 1 |
| 10 | 1 | Down | none |

It finishes the upward stops before turning. First come, first served would travel much more.

### A controller that joins it together

```csharp
public record HallCall(int Floor, Direction Wanted);

public class ElevatorController
{
    private readonly ConcurrentQueue<HallCall> _calls = new();   // buttons add from any thread
    private readonly IReadOnlyList<Elevator> _lifts;
    private readonly IScheduler _scheduler;

    public ElevatorController(IReadOnlyList<Elevator> lifts, IScheduler scheduler)
        => (_lifts, _scheduler) = (lifts, scheduler);

    public void Call(HallCall call) => _calls.Enqueue(call);

    public void Tick()   // one control loop calls this
    {
        while (_calls.TryDequeue(out var call))
            _scheduler.Pick(_lifts, call.Floor, call.Wanted).AddStop(call.Floor);

        foreach (var lift in _lifts) lift.Step();
    }
}
```

Only the loop changes the lifts, so they need no locks.

### States

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Moving: new stop
    Moving --> DoorsOpen: reached stop
    DoorsOpen --> Moving: doors closed, more stops
    DoorsOpen --> Idle: doors closed, no stops
    Idle --> Maintenance
    Maintenance --> Idle
```

Draw this if asked about doors. The **State pattern** puts each state's rules in its own class. An enum with a `switch` is enough for a small design.

### Testing it

```csharp
[Fact]
public void Lift_reaches_the_floor_it_was_asked_for()
{
    var lift = new Elevator { Id = 1 };
    lift.AddStop(3);

    for (var i = 0; i < 3; i++) lift.Step();

    Assert.Equal(3, lift.Floor);
}
```

A `Step` method with no timers or threads makes testing easy. Say this; interviewers like it.

### Extensions to offer

- Keep separate stops for up and down calls, so a lift stops only for its direction.
- Skip hall calls when the lift is full.
- Change the strategy at busy hours, for example send idle lifts to the ground floor in the morning.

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

## Interview questions

### Q1. What classes would you create?

**Say this first:** Elevator, controller, scheduler and requests. The lift moves; the scheduler chooses.

<details>
<summary>Deeper answer</summary>

Doors and displays can be small classes too. Do not add classes that have no job yet.

</details>

**Follow-ups:**
- What is the difference between a hall call and a car call?

### Q2. Which scheduling method did you use?

**Say this first:** A direction sweep: keep going while stops lie ahead, then turn.

<details>
<summary>Deeper answer</summary>

It avoids needless travel and stops one floor from being ignored forever. SCAN goes to the end floor; LOOK turns at the last request.

</details>

**Follow-ups:**
- Can a floor still wait a long time?

### Q3. Why an interface for the scheduler?

**Say this first:** The method changes by building and time of day, and tests can swap it.

<details>
<summary>Deeper answer</summary>

This is the **Strategy pattern**: the same call, with different logic behind it. The lift class does not change.

</details>

**Follow-ups:**
- Which SOLID principle does this show?

### Q4. How do you handle button presses at the same time?

**Say this first:** Put requests in a thread-safe queue. One loop owns the lift state.

<details>
<summary>Deeper answer</summary>

Locking every field is harder to get right. A single owner removes most races.

</details>

**Follow-ups:**
- What is a race condition?

**Avoid saying:** "`List` is fine for many threads." It is not.

### Q5. One lift breaks. What happens?

**Say this first:** Mark it out of service, skip it in the scheduler and hand its hall calls to others.

<details>
<summary>Deeper answer</summary>

Car calls inside the broken lift cannot move. An alarm and a manual process cover that case.

</details>

**Follow-ups:**
- How does the fire mode differ?

### Q6. How would you add a VIP or emergency priority?

**Say this first:** A priority on the request, handled by the scheduler, with a clear rule to return to normal.

<details>
<summary>Deeper answer</summary>

Keep the rule out of the lift's movement code. Then normal behaviour stays tested.

</details>

**Follow-ups:**
- Could normal users starve?

### Q7. How would you change the design so a lift stops only for calls in its direction?

**Say this first:** Keep two sets of stops, one for up and one for down.

<details>
<summary>Deeper answer</summary>

Going up, serve the up set and any car calls. At the highest point, switch to the down set. A down call at floor 5 then waits while the lift passes upward.

</details>

**Follow-ups:**
- Which test would prove this?

## Common mistakes

- One giant class with every rule.
- Using `Thread.Sleep` inside the lift class.
- Forgetting the idle state.
- Designing for 100 rules before the basic movement works.

## Remember this

- Lift moves. Scheduler chooses.
- Keep direction until no stops remain ahead.
- Put the choosing rule behind an interface.
- State the limits of your simple model.
