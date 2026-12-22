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

## Remember this

- Title and physical copy are different classes.
- Policies hold the rules that change.
- Pass the date in.
- Think about reservations and lost books.
