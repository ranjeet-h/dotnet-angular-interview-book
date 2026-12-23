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

### Scope and rough numbers

Example numbers: 5,000 employees, two punches a day each. That is 10,000 punches a day, about 3.6 million a year. One SQL Server handles this easily. So spend your time on correct rules, not on scale.

### The request states

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Approved
    Pending --> Rejected
    Pending --> Cancelled
    Approved --> Cancelled
```

Rejected and cancelled requests add a reversing ledger entry. Nothing is deleted.

### Counting leave days

```csharp
// .NET 6 and later. Weekly offs and holidays come from the company's own tables.
public static int WorkingDays(DateOnly from, DateOnly to,
    ISet<DayOfWeek> weeklyOff, ISet<DateOnly> holidays)
{
    var count = 0;
    for (var day = from; day <= to; day = day.AddDays(1))
    {
        if (!weeklyOff.Contains(day.DayOfWeek) && !holidays.Contains(day))
            count++;
    }
    return count;
}
```

Ask about half days and "sandwich" rules. Some companies count a weekend between two leave days.

### Overlap check

```sql
-- Two ranges overlap when each starts before the other ends.
SELECT 1 FROM LeaveRequests
WHERE EmployeeId = @emp
  AND Status IN ('Pending', 'Approved')
  AND FromDate <= @to AND ToDate >= @from;
```

Run it in the same transaction as the insert, with a lock as above. Otherwise two requests can both pass.

### Monthly accrual that is safe to repeat

```sql
CREATE UNIQUE INDEX UX_Accrual
ON LeaveLedger (EmployeeId, LeaveType, AccrualMonth)
WHERE AccrualMonth IS NOT NULL;   -- AccrualMonth: an extra date column for credits
```

A job in Azure Functions with a timer trigger can add credits. Running it twice changes nothing.

### Approval levels

Store the steps as rows: request, level, approver, decision, time. Then one-level and three-level approval use the same code. When an approver is away, a delegate rule or an escalation after some days helps.

### Sending data to payroll

Payroll needs a fixed result for a month. After the cut-off, **lock** the month. Later corrections go into the next month as adjustments. Export a file or call an API, and record what was sent.

### Who can see what

| Role | Can see |
|---|---|
| Employee | Own records |
| Manager | Their team |
| HR | Their company |

Check this in the API, not only by hiding buttons in Angular. Filter every query by company ID.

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

## Interview questions

### Q1. Why a ledger and not a balance column?

**Say this first:** A ledger shows how the balance was reached. I can audit it and correct it with a new row.

<details>
<summary>Deeper answer</summary>

A single column is overwritten and hides history. If summing gets slow, keep a stored total updated in the same transaction.

</details>

**Follow-ups:**
- How do you handle year-end carry forward?

### Q2. Two requests arrive at the same moment. What happens?

**Say this first:** The balance check locks the rows, so the second waits and sees the new balance.

<details>
<summary>Deeper answer</summary>

`UPDLOCK` with `HOLDLOCK` keeps the range locked until commit. An index keeps that range narrow. A database lock works across many servers, unlike a C# `lock`.

</details>

**Follow-ups:**
- Would optimistic concurrency also work?

**Avoid saying:** "I check the balance in the Angular form."

### Q3. How do you handle rules that differ by company?

**Say this first:** Put limits, accrual rates and approval levels in tables with effective dates.

<details>
<summary>Deeper answer</summary>

An effective date keeps old requests under old rules. For very different logic, use a policy interface with a few implementations.

</details>

**Follow-ups:**
- Would you build a rule engine?

### Q4. A biometric device was offline for a day. What happens?

**Say this first:** It uploads later. A unique key makes repeated uploads harmless.

<details>
<summary>Deeper answer</summary>

Attendance for that day is recalculated when late data arrives. Show the day as incomplete until then.

</details>

**Follow-ups:**
- What if the device clock is wrong?

### Q5. How do you handle night shifts and time zones?

**Say this first:** Store UTC, keep the site's time zone, and assign punches to a shift.

<details>
<summary>Deeper answer</summary>

A shift from 22:00 to 06:00 belongs to the day it starts, by a common rule. Confirm the company rule.

</details>

**Follow-ups:**
- What about daylight saving for foreign sites?

### Q6. A monthly job ran twice. How do you protect the data?

**Say this first:** Each credit has a unique key by employee, type and month, so the second insert fails.

<details>
<summary>Deeper answer</summary>

Make the job skip existing rows and log the count. Jobs should be safe to run again after a crash.

</details>

**Follow-ups:**
- How would you rerun for one employee?

### Q7. HR changes a holiday after leave was approved. What happens?

**Say this first:** Recalculate the affected requests and post an adjustment to the ledger.

<details>
<summary>Deeper answer</summary>

Find approved requests that cover the date. Add a credit for each, with a note that names the change. Tell the employee. Closed payroll months get the correction in the next month.

</details>

**Follow-ups:**
- Why not edit the old ledger row?

### Q8. How would you make the monthly report fast?

**Say this first:** Index by company and date, then build a summary table after each day closes.

<details>
<summary>Deeper answer</summary>

A job turns raw punches into one row per employee per day. Reports read that table. It can be rebuilt from the raw data when a rule changes.

</details>

**Follow-ups:**
- How fresh must the report be?

## Common mistakes

- Using `float` for days, so half days add up wrongly.
- Counting calendar days instead of working days.
- Letting a manager approve their own request.
- Changing closed payroll months.

## Remember this

- Use a ledger, not a single number.
- Make repeated input harmless.
- Lock or update conditionally when balances change.
- Store UTC and handle shifts.
- Keep an audit trail.
