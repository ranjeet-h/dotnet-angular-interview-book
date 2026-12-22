# Liskov substitution principle

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your app has a `BankAccount` class with a `Withdraw` method. A new developer adds `FixedDepositAccount` as a child class. A fixed deposit does not allow withdrawal, so the method throws an exception.

Now the monthly charges job runs. It loops over all accounts and calls `Withdraw`. It worked for years. Tonight it crashes in the middle, because one account in the list is a fixed deposit.

The code compiled with no warning. The design was wrong. The Liskov substitution principle helps you see this before release.

## The idea in plain words

Think of a cab booking. You book a sedan. The company sends a different car from the same class. You still reach your office, with the same number of seats and the same price. You do not care which car came.

Now they send a car that cannot go on the highway. It is still "a car". But it broke the promise that you booked.

- The booking promise is the base class or interface.
- The car that arrives is the child class.
- You are the calling code.

**Liskov substitution principle (LSP):** you can use a child class wherever the code expects the parent class, and the program still works correctly.

Barbara Liskov presented the idea in 1987. It is the "L" in SOLID.

## How it works

The compiler checks only the method names and types. LSP is about **behaviour**, which the compiler cannot check. A child class must follow these rules:

1. **Do not ask for more.** If the parent accepts any amount above zero, the child must not demand at least 500. Rules on the input are called **preconditions**.
2. **Do not promise less.** If the parent never returns `null`, the child must not return `null`. Promises about the result are called **postconditions**.
3. **Keep what is always true.** If the balance can never be negative in the parent, it stays so in the child. Such a rule is called an **invariant**.
4. **Do not throw new kinds of exceptions.** The caller is not ready for `NotSupportedException` from a normal method.

```mermaid
flowchart TD
    Q[Child class replaces parent] --> A{Accepts all the inputs the parent accepts?}
    A -->|No| X[Breaks LSP]
    A -->|Yes| B{Keeps all the promises on results?}
    B -->|No| X
    B -->|Yes| C{Throws only errors the caller expects?}
    C -->|No| X
    C -->|Yes| OK[Safe to substitute]
```

When a child cannot follow the rules, it should not be a child of that class. Change the class design.

## Code you would write at work

Before: the child breaks the promise of the parent.

```csharp
public class BankAccount
{
    public decimal Balance { get; protected set; }
    public void Deposit(decimal amount) => Balance += amount;

    public virtual void Withdraw(decimal amount)
    {
        if (amount > Balance) throw new InvalidOperationException("Low balance");
        Balance -= amount;
    }
}

public class FixedDepositAccount : BankAccount
{
    // The caller has a BankAccount and does not expect this.
    public override void Withdraw(decimal amount) =>
        throw new NotSupportedException("Fixed deposit is locked");
}
```

After: the base class holds only what is true for all accounts.

```csharp
public abstract class Account
{
    public decimal Balance { get; protected set; }
    public void Deposit(decimal amount) => Balance += amount;
}

public interface IWithdrawable
{
    void Withdraw(decimal amount);
}

public class SavingsAccount : Account, IWithdrawable
{
    public void Withdraw(decimal amount)
    {
        if (amount > Balance) throw new InvalidOperationException("Low balance");
        Balance -= amount;
    }
}

public class FixedDepositAccount : Account { } // no Withdraw, so no broken promise
```

Now the job can ask only for accounts that allow withdrawal. The compiler helps you.

```csharp
public void ChargeMonthlyFee(IEnumerable<IWithdrawable> accounts, decimal fee)
{
    foreach (var account in accounts)
        account.Withdraw(fee); // a fixed deposit can never be in this list
}

// The caller filters by ability, not by class name:
// ChargeMonthlyFee(allAccounts.OfType<IWithdrawable>(), 50m);
```

A **contract test** checks every child against the same promise. This example uses xUnit:

```csharp
public abstract class WithdrawableContractTests
{
    protected abstract IWithdrawable CreateWithBalance(decimal balance);

    [Fact]
    public void Withdraw_within_balance_does_not_throw()
    {
        var account = CreateWithBalance(100m);
        account.Withdraw(40m); // every implementation must allow this
    }
}

public class SavingsAccountTests : WithdrawableContractTests
{
    protected override IWithdrawable CreateWithBalance(decimal balance)
    {
        var account = new SavingsAccount();
        account.Deposit(balance);
        return account;
    }
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | The framework has known weak spots. An array implements `IList<T>`, but `Add` throws `NotSupportedException`. .NET 4.5 added `IReadOnlyList<T>`. | "`IReadOnlyList<T>` is the honest type when the caller only reads." |
| C# 4 and later | `out` and `in` on generic interfaces let the compiler check safe replacement. `IEnumerable<string>` can be used as `IEnumerable<object>`. | "Covariance is substitution checked by the compiler." |
| .NET 5 and later (C# 9) | An override of a class method can return a more specific type. This is called a covariant return type. | "A child may promise more in its result. That is safe." |
| Nullable reference types (C# 8 and later) | The compiler warns when an override returns `string?` but the parent promised `string`. | "Null warnings catch one kind of broken promise." |

The principle itself did not change. The compiler now catches a few more cases.

## Interview questions

### Q1. What is the Liskov substitution principle?

**Say this first:** I should be able to use a child class anywhere the parent class is expected, and nothing should break. The child must keep the promises of the parent, not only its method names.

<details>
<summary>Deeper answer</summary>

The compiler checks the **signature**: name, parameters and return type. LSP is about behaviour. A child that throws `NotSupportedException`, returns `null` or ignores the call can compile and still break the caller.

LSP applies to interfaces too. Every class that implements `IOrderRepository` must behave in the way callers expect.

</details>

**Follow-ups:**
- Can you give an example that breaks it?
- Does it apply to interfaces?

**Avoid saying:** "It means a parent variable can hold a child object." That is polymorphism. LSP says the program must still be correct after that.

### Q2. Why is the Square and Rectangle example a problem?

**Say this first:** In maths, a square is a rectangle. In code, a rectangle lets me set width and height separately. A square cannot allow that, so it surprises the caller.

<details>
<summary>Deeper answer</summary>

```csharp
public class Rectangle
{
    public virtual int Width { get; set; }
    public virtual int Height { get; set; }
    public int Area => Width * Height;
}

public class Square : Rectangle
{
    public override int Width  { set { base.Width = value; base.Height = value; } }
    public override int Height { set { base.Width = value; base.Height = value; } }
}

Rectangle r = new Square();
r.Width = 5;
r.Height = 4;
Console.WriteLine(r.Area); // 16, but the caller expects 20
```

The last line sets both sides to 4. So the area is 16.

Two good fixes:

- Make both classes implement an `IShape` interface with only `Area`.
- Make the shapes **immutable**. That means the values cannot change after creation, so the problem goes away.

</details>

**Follow-ups:**
- How would you redesign it?
- Would it still break if the properties had no setters?

**Avoid saying:** "A square is a rectangle, so inheritance is right." The "is-a" test must be about behaviour, not only about the words.

### Q3. How do you find code that breaks this principle?

**Say this first:** I look for `NotImplementedException` or `NotSupportedException` in an override. I look for empty overrides. I also look for callers that check the type, like `if (account is FixedDepositAccount)`.

<details>
<summary>Deeper answer</summary>

Other signs:

- An override that returns `null` when the parent never does.
- An override that needs a special call first, such as `Init()`.
- A comment like "do not call this for type X".
- Unit tests of the parent that fail when you run them on the child.

A type check in the caller is a strong sign. The caller had to learn about one child, because that child does not behave.

</details>

**Follow-ups:**
- Is every `is` check bad?
- How do contract tests help?

**Avoid saying:** "The compiler will tell me." It checks types, not behaviour.

### Q4. Does the .NET framework itself break it anywhere?

**Say this first:** Yes. An array implements `IList<int>`, but `Add` throws `NotSupportedException`. So code that takes an `IList<int>` and calls `Add` can fail at run time.

<details>
<summary>Deeper answer</summary>

```csharp
IList<int> numbers = new[] { 1, 2, 3 };
Console.WriteLine(numbers.IsReadOnly); // True
numbers.Add(4);                        // throws NotSupportedException
```

The interface has an `IsReadOnly` property for this reason. The caller must check it. A cleaner choice is `IReadOnlyList<T>`, which has no `Add` at all.

Array covariance is another example. `object[] items = new string[1]; items[0] = 5;` compiles, but it throws `ArrayTypeMismatchException`.

</details>

**Follow-ups:**
- What should a method accept if it only reads a list?
- Why is `List<string>` not a `List<object>`?

**Avoid saying:** "Microsoft code always follows SOLID." Frameworks make trade-offs too.

### Q5. How is it linked to the open-closed principle?

**Say this first:** Open-closed says I add a new class instead of editing old code. That works only if the new class behaves as the old code expects. Liskov gives me that safety.

<details>
<summary>Deeper answer</summary>

Say a payment service loops over `IPaymentMethod` objects. You add `CashOnDelivery`, and its `Charge` method throws an exception. Now you must edit the loop to skip it. The old code is no longer closed. So a broken LSP soon breaks OCP.

</details>

**Follow-ups:**
- How would you model cash on delivery then?
- How is it linked to interface segregation?

**Avoid saying:** "They are separate rules with no link."

### Q6. How do you fix a class that breaks the principle?

**Say this first:** First I ask whether it is really a child. Usually I move the odd method out of the base class into a small interface. Only the classes that support it implement that interface.

<details>
<summary>Deeper answer</summary>

You have three main choices:

1. **Split the contract.** Put `Withdraw` in `IWithdrawable`, as in the code above.
2. **Use composition.** The new class holds the old one as a field and uses only what it needs.
3. **Make the promise wider.** Add `CanWithdraw` to the base class, so every caller knows to check first. This is weaker, because callers can forget.

</details>

**Follow-ups:**
- When do you choose composition over inheritance?
- What if you cannot change the base class?

**Avoid saying:** "I would catch the exception in the caller." That hides the design problem.

### Q7. Can a child class throw an exception that the parent does not?

**Say this first:** It should not throw a new kind of error that callers do not expect. It can throw an exception that is part of the contract, or a child of that exception type.

<details>
<summary>Deeper answer</summary>

C# has no checked exceptions, so the compiler does not help. The contract lives in the documentation and tests. If the parent says "throws `InvalidOperationException` for low balance", a child may throw it too. It may also throw a class derived from it. A `NotSupportedException` for a normal call is a broken promise.

A repository can wrap a `SqlException` in your own exception. Then callers do not depend on SQL Server.

</details>

**Follow-ups:**
- Where do you document the exceptions of an interface?
- Why wrap low-level exceptions?

**Avoid saying:** "Any exception is fine because C# does not check them."

## Mistakes in real projects

1. **`throw new NotImplementedException()` left in an override.** Fix: split the interface, or finish the method.
2. **Inheriting only to reuse code.** `ReportService : EmailService` just to get one helper method. Fix: inject the helper instead.
3. **A fake repository that behaves differently.** The in-memory fake compares text with case, but SQL Server often does not. The test passes and production fails. Fix: run the same contract tests on both.
4. **An override that does not call `base`.** For example, a WebForms page overrides `OnInit` without `base.OnInit(e)`. Fix: call the base method when it has work to do.
5. **Hiding with `new` instead of `override`.** The parent method runs when the variable has the parent type. Fix: use `virtual` and `override`.

## Compare with

| | Liskov substitution | Polymorphism |
| --- | --- | --- |
| What it is | A design rule | A language feature |
| Who checks it | You, with reviews and tests | The compiler and the runtime |
| Question | "Does the program stay correct?" | "Which method runs?" |
| Broken example | An override that throws `NotSupportedException` | It still works, and runs that override |

See also [interface segregation principle](interface-segregation-principle.md). It is the usual way to fix an LSP problem.

## Where I used this

- Search your project for `NotImplementedException`. Which interface caused it?
- Did a child class ever break a loop or a job that worked before?
- Did your test fake behave differently from the real SQL Server repository?
- When did you choose composition instead of inheritance, and why?

## Remember this

- A child must work anywhere the parent works.
- Do not ask for more, do not promise less, do not throw new kinds of errors.
- The compiler checks the signature. LSP is about behaviour.
- Signs: `NotSupportedException`, empty overrides, `if (x is Child)` in callers.
- Usual fix: move the odd method to a small interface, or use composition.
