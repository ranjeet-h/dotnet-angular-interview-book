# Design a leave and attendance system

> Type: D · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

Employees mark attendance, apply for leave and see their balance. Managers approve. HR sends data to payroll.

## Ask first

- How many employees and how many companies?
- Which leave types? Do they carry forward to next year?
- Is approval one level or many?
- How is attendance marked: web, mobile or a biometric device?
- Are there shifts, night work and different time zones?
- What does payroll need, and when?

## The key decision

Do not store only a balance number. Store every change in a **ledger**, a list of credits and debits. The balance is the sum.

Then you can explain any balance, and fix errors with a new entry.

## Big picture diagram

```mermaid
flowchart LR
    E[Angular app] --> API[ASP.NET Core API]
    M[Biometric device] --> API
    API --> DB[(SQL Server)]
    API --> Q[[Service Bus]]
    Q --> N[Email to manager]
    J[Monthly job] --> DB
    DB --> P[Payroll export]
```

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Approved
    Pending --> Rejected
    Pending --> Cancelled
    Approved --> Cancelled
```

## Choices and trade-offs

- **Rules in code or in tables:** rules differ by company and change often. Put limits and accrual rates in tables.
- **Calculate balance each time or keep a total:** summing is simple. Add a stored total only if it is slow.
- **Hold on apply or on approval:** hold days when the user applies. Otherwise two requests can use the same days.
- **One database per company or shared:** shared with a company id is cheaper. Every query must filter by it.

## Deep dive

```sql
CREATE TABLE LeaveLedger (
    Id          bigint IDENTITY PRIMARY KEY,
    EmployeeId  int NOT NULL,
    LeaveType   varchar(10) NOT NULL,
    Days        decimal(5,1) NOT NULL,   -- positive credit, negative debit
    RequestId   int NULL,
    CreatedAt   datetime2 NOT NULL DEFAULT SYSUTCDATETIME()
);

CREATE TABLE Punches (
    Id         bigint IDENTITY PRIMARY KEY,
    DeviceId   varchar(30) NOT NULL,
    EmployeeId int NOT NULL,
    PunchedAt  datetime2 NOT NULL,        -- UTC
    CONSTRAINT UQ_Punch UNIQUE (DeviceId, EmployeeId, PunchedAt)
);
```

The unique key lets a device resend its data safely.

Applying for leave must not be a plain check then insert. Lock the employee's balance work for the transaction.

```sql
BEGIN TRAN;
    DECLARE @balance decimal(5,1) =
        (SELECT ISNULL(SUM(Days), 0)
         FROM LeaveLedger WITH (UPDLOCK, HOLDLOCK)
         WHERE EmployeeId = @emp AND LeaveType = @type);

    IF @balance >= @days
        INSERT INTO LeaveLedger (EmployeeId, LeaveType, Days, RequestId)
        VALUES (@emp, @type, -@days, @requestId);
COMMIT;
```

An index on `(EmployeeId, LeaveType)` keeps the locked range small. A rejected request adds a credit that reverses the debit.

Also reject dates that overlap another active request. Skip holidays and weekly offs when counting days.

## What can fail

- **Two requests at once:** the lock stops double spending.
- **Device offline:** it sends later. The unique key removes repeats.
- **Missing punch-out:** show it as incomplete and let the employee ask for a fix.
- **Monthly accrual job runs twice:** add a unique key on employee, type and month.
- **Time zones:** store UTC and the site's time zone.
- **Night shift:** a shift can cross midnight. Count it by shift, not by calendar day.

## Good vs average answer

| Average | Good |
|---|---|
| One balance column | A ledger with history |
| Ignores overlaps | Blocks overlapping leave |
| Hard-codes rules | Stores rules per company |
| No audit | Records who approved and when |

## Remember this

- Use a ledger, not a single number.
- Make repeated input harmless.
- Lock or update conditionally when balances change.
- Store UTC and handle shifts.
- Keep an audit trail.
