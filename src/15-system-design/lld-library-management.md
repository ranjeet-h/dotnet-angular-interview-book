# LLD: library management

> Type: D · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

Design classes to lend, return and reserve books.

## Ask first

- Can the library have many copies of one book?
- How many books can a member borrow, and for how long?
- Is there a fine for late return?
- Can a member reserve a book that is out?
- Can a loan be renewed?

## The key decision

Separate the **book** from its **copy**. A book is the title and author. A copy is the physical item on the shelf. Members borrow copies.

Missing this split is the most common mistake.

## Big picture diagram

```mermaid
classDiagram
    Book "1" --> "many" BookCopy
    Member "1" --> "many" Loan
    Loan --> BookCopy
    Book "1" --> "many" Reservation
    Reservation --> Member
```

## Choices and trade-offs

- **Status field or history:** a status is easy to query. Loan rows keep history. Use both.
- **Rules inside `Member` or in a policy class:** limits differ by member type. A policy class is easier to change.
- **Reservation queue:** first come, first served is fair and simple.

## Deep dive

```csharp
public record Book(string Isbn, string Title, string Author);

public enum CopyStatus { Available, Lent, OnHold }

public class BookCopy
{
    public required string Barcode { get; init; }
    public required Book Book { get; init; }
    public CopyStatus Status { get; set; }
}

public class Loan
{
    public required BookCopy Copy { get; init; }
    public required Member Member { get; init; }
    public DateOnly Due { get; set; }          // .NET 6 and later
    public DateOnly? Returned { get; set; }
}

public class Member
{
    public required int Id { get; init; }
    public List<Loan> Loans { get; } = new();
    public int ActiveLoans => Loans.Count(l => l.Returned is null);
}
```

`required` needs C# 11 or later.

```csharp
public interface ILoanPolicy
{
    int MaxBooks(Member m);
    int Days(Member m);
    decimal Fine(int daysLate);
}

public class LibraryService
{
    private readonly ILoanPolicy _policy;
    private readonly Dictionary<string, Queue<Member>> _waiting = new();
    private readonly object _gate = new();

    public LibraryService(ILoanPolicy policy) => _policy = policy;

    public Loan Lend(BookCopy copy, Member member, DateOnly today)
    {
        lock (_gate)
        {
            if (copy.Status != CopyStatus.Available)
                throw new InvalidOperationException("Copy is not available");
            if (member.ActiveLoans >= _policy.MaxBooks(member))
                throw new InvalidOperationException("Loan limit reached");

            var loan = new Loan { Copy = copy, Member = member,
                                  Due = today.AddDays(_policy.Days(member)) };
            member.Loans.Add(loan);
            copy.Status = CopyStatus.Lent;
            return loan;
        }
    }

    public decimal Return(Loan loan, DateOnly today)
    {
        lock (_gate)
        {
            if (loan.Returned is not null)
                throw new InvalidOperationException("Already returned");
            loan.Returned = today;

            var isbn = loan.Copy.Book.Isbn;
            var reserved = _waiting.TryGetValue(isbn, out var q) && q.Count > 0;
            loan.Copy.Status = reserved ? CopyStatus.OnHold : CopyStatus.Available;

            var late = Math.Max(0, today.DayNumber - loan.Due.DayNumber);
            return _policy.Fine(late);
        }
    }

    public void Reserve(Book book, Member member)
    {
        lock (_gate)
        {
            if (!_waiting.TryGetValue(book.Isbn, out var q))
                _waiting[book.Isbn] = q = new Queue<Member>();
            if (!q.Contains(member)) q.Enqueue(member);
        }
    }
}
```

A next step is lending an `OnHold` copy to the first member in the queue. Then remove them from the queue.

### A policy class

```csharp
public class StandardPolicy : ILoanPolicy
{
    public int MaxBooks(Member m) => 3;
    public int Days(Member m) => 14;
    public decimal Fine(int daysLate) => daysLate * 5m;   // example rate
}
```

Faculty members could get another policy. The service does not change.

### Lending a held copy

Store who the copy is held for. Only that member may borrow it.

```csharp
public Loan HandOver(BookCopy copy, Member member, DateOnly today)
{
    lock (_gate)
    {
        var queue = _waiting.GetValueOrDefault(copy.Book.Isbn);   // .NET Core 2.0 and later
        if (copy.Status != CopyStatus.OnHold || queue is null || queue.Count == 0
            || queue.Peek() != member)
            throw new InvalidOperationException("This copy is not held for you");
        if (member.ActiveLoans >= _policy.MaxBooks(member))
            throw new InvalidOperationException("Loan limit reached"); // keeps the place in the queue

        queue.Dequeue();
        copy.Status = CopyStatus.Available;   // nobody else can see this: we still hold the lock
        return Lend(copy, member, today);
    }
}
```

`lock` is re-entrant for the same thread. So `HandOver` may call `Lend` while it holds the lock.
If `HandOver` released the lock first, another member could take the copy.

### The same design with a database

```sql
CREATE TABLE Loans (
    Id         int IDENTITY PRIMARY KEY,
    CopyId     int NOT NULL,
    MemberId   int NOT NULL,
    DueOn      date NOT NULL,
    ReturnedOn date NULL
);

-- One open loan per copy, even with many servers.
CREATE UNIQUE INDEX UX_Loans_OpenCopy ON Loans (CopyId) WHERE ReturnedOn IS NULL;
```

The filtered unique index is the real guard. The C# check only gives a friendly message.

### Searching

A catalogue search by title or author is a query over `Books`. Return a page of results with the count of free copies.

```csharp
var page = await db.Books
    .Where(b => b.Title.StartsWith(term))
    .OrderBy(b => b.Title)
    .Select(b => new { b.Title, b.Author,
                       Free = b.Copies.Count(c => c.Status == CopyStatus.Available) })
    .Take(20)
    .ToListAsync();
```

### A test to mention

Lend up to the limit, then expect the next call to fail. Return late and check the fine. Pass `today` in, so tests do not depend on the real date.

## What can fail

- **Same copy lent twice:** the lock stops it in one process. A database needs a unique active loan.
- **Lost book:** add a `Lost` status and a charge.
- **Reserved member never collects:** expire the hold after some days.
- **Holiday due date:** move the date in the policy.

## Good vs average answer

| Average | Good |
|---|---|
| One `Book` class with a count | Book and copy are separate |
| Fine logic inside `Return` with numbers | Fine rule in a policy |
| Uses text for status | Uses an enum |
| No history | Keeps loan records |

## Interview questions

### Q1. What are the main classes?

**Say this first:** Book, copy, member, loan, a loan policy and a service that applies rules.

<details>
<summary>Deeper answer</summary>

A loan joins a copy and a member for a period. Reservation is about the book, not one copy.

</details>

**Follow-ups:**
- Why is `Loan` its own class?

### Q2. Why separate `Book` and `BookCopy`?

**Say this first:** Title details are shared. Status and barcode belong to each physical copy.

<details>
<summary>Deeper answer</summary>

Without it you repeat title data and cannot say which copy is out.

</details>

**Follow-ups:**
- Where does an e-book fit?

### Q3. Where do borrowing rules live?

**Say this first:** In a policy behind an interface, chosen by member type.

<details>
<summary>Deeper answer</summary>

It keeps `if member is student` checks out of the service. A new member type adds a class.

</details>

**Follow-ups:**
- Would you use inheritance for members?

### Q4. Two librarians lend the same copy at once. What happens?

**Say this first:** In one process a lock stops it. With many servers, the database index does.

<details>
<summary>Deeper answer</summary>

Catch the unique violation and show "already lent". Do not rely on reading the status first.

</details>

**Follow-ups:**
- Which SQL error numbers mean a duplicate key?

**Avoid saying:** "It cannot happen."

### Q5. How do you calculate a fine?

**Say this first:** Days late from the due date, passed to the policy.

<details>
<summary>Deeper answer</summary>

Use `decimal` for money. Ask about holidays, a maximum fine and grace days.

</details>

**Follow-ups:**
- When is the fine recorded?

### Q6. How would you add notifications?

**Say this first:** Raise an event when a reserved book returns, and let a notifier handle it.

<details>
<summary>Deeper answer</summary>

The library service should not know about email. This is the Observer idea, or a domain event.

</details>

**Follow-ups:**
- What if sending fails?

### Q7. How would you allow renewal?

**Say this first:** A method that moves the due date, only if nobody is waiting and the limit is not reached.

<details>
<summary>Deeper answer</summary>

The policy gives the maximum number of renewals. The loan keeps a count. An overdue loan is usually refused until the fine is paid; confirm that rule.

</details>

**Follow-ups:**
- Where would you store the renewal count?

## Common mistakes

- One `Book` class with an `IsAvailable` flag.
- Throwing `Exception` with no clear message.
- Reading `DateTime.Now` inside rule code.
- Making every class a singleton.

## Remember this

- Title and physical copy are different classes.
- Policies hold the rules that change.
- Pass the date in.
- Think about reservations and lost books.
