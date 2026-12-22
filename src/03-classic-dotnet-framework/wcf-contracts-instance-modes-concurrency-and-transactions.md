# WCF contracts, instance modes, concurrency and transactions

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

A bank team builds a WCF service for fund transfers. In testing, it works. In production, 200 users call it at once. Some calls see another user's data. Some transfers debit one account but never credit the other.

The first bug came from one shared service object with a field in it. The second came from two database updates with no transaction. WCF gives you settings for both: **instance modes**, **concurrency modes** and **transactions**. Interviewers ask about them because old banking, insurance and healthcare systems in India still run on WCF.

## The idea in plain words

Think of a bank branch.

- The **contracts** are the printed forms. A form says which fields you fill and what you get back.
- The **instance mode** decides how many clerks the bank uses. One new clerk per customer, one clerk per customer for the whole visit, or one clerk for everyone.
- The **concurrency mode** decides how many customers one clerk serves at the same time.
- A **transaction** is the rule that a transfer either fully happens or does not happen at all.

**WCF (Windows Communication Foundation)** is the .NET Framework library for building services that talk over SOAP, TCP, named pipes and other channels. Contracts describe the service. Behaviours decide how the service object lives and runs.

## How it works

1. **Service contract.** You mark an interface with `[ServiceContract]`. This says "this interface is a service".
2. **Operation contract.** You mark each method with `[OperationContract]`. Only marked methods are exposed to clients.
3. **Data contract.** You mark classes with `[DataContract]` and each property with `[DataMember]`. This tells the serializer what goes on the wire. The **wire** means the network message.
4. **Fault contract.** You mark an operation with `[FaultContract(typeof(MyFault))]`. Then you throw `FaultException<MyFault>`. The client gets a typed SOAP fault, not a vague error.
5. **Message contract.** You use `[MessageContract]` only when you must control SOAP headers and body yourself.
6. **Instance mode.** You set `InstanceContextMode` on `[ServiceBehavior]`. It has three values: `PerCall`, `PerSession` and `Single`.
7. **Concurrency mode.** You set `ConcurrencyMode` on `[ServiceBehavior]`. It has three values: `Single`, `Reentrant` and `Multiple`.
8. **Transactions.** You allow a transaction to flow from client to service with `[TransactionFlow]`. You make the method run inside one with `[OperationBehavior(TransactionScopeRequired = true)]`.

Here is how the three instance modes treat calls:

| Instance mode | One service object per… | State kept between calls? | Default? |
| --- | --- | --- | --- |
| `PerCall` | each call | No | No |
| `PerSession` | each client proxy (session) | Yes, for that client | Yes |
| `Single` | the whole service host | Yes, shared by everyone | No |

`PerSession` only works if the binding supports sessions. `basicHttpBinding` has no sessions, so the service behaves like `PerCall` there. `wsHttpBinding` and `netTcpBinding` support sessions.

Here is what the concurrency modes mean:

| Concurrency mode | What it means |
| --- | --- |
| `Single` (default) | One thread at a time per service object. Other calls wait in a queue. |
| `Reentrant` | One thread at a time, but the object may call out and accept a call back in. Used with callbacks. |
| `Multiple` | Many threads at once on the same object. You must lock shared data yourself. |

```mermaid
flowchart LR
    C1[Client A] --> H[Service host]
    C2[Client B] --> H
    H -->|PerCall| P1[New object for every call]
    H -->|PerSession| P2[One object per client proxy]
    H -->|Single| P3[One object for all clients]
```

## Code you would write at work

Contracts for a transfer service (.NET Framework 4.x, `System.ServiceModel`):

```csharp
[ServiceContract(SessionMode = SessionMode.Allowed)]
public interface ITransferService
{
    [OperationContract]
    [FaultContract(typeof(TransferFault))] // client gets a typed error
    [TransactionFlow(TransactionFlowOption.Allowed)] // join the client's transaction if it sends one
    void Transfer(TransferRequest request);

    [OperationContract(IsOneWay = true)] // client does not wait; must return void
    void LogAudit(string message);
}

[DataContract]
public class TransferRequest
{
    [DataMember(IsRequired = true)] public string FromAccount { get; set; }
    [DataMember(IsRequired = true)] public string ToAccount { get; set; }
    [DataMember] public decimal Amount { get; set; }
}

[DataContract]
public class TransferFault
{
    [DataMember] public string Code { get; set; }
    [DataMember] public string Message { get; set; }
}
```

The service, with safe instance and concurrency settings:

```csharp
// PerCall: no shared fields between users, so no thread-safety bugs.
[ServiceBehavior(InstanceContextMode = InstanceContextMode.PerCall,
                 ConcurrencyMode = ConcurrencyMode.Single)]
public class TransferService : ITransferService
{
    [OperationBehavior(TransactionScopeRequired = true, TransactionAutoComplete = true)]
    public void Transfer(TransferRequest request)
    {
        if (request.Amount <= 0)
            throw new FaultException<TransferFault>(
                new TransferFault { Code = "AMOUNT", Message = "Amount must be positive" },
                new FaultReason("Invalid amount"));

        // Both updates join the same transaction. If either throws, both roll back.
        _accounts.Debit(request.FromAccount, request.Amount);
        _accounts.Credit(request.ToAccount, request.Amount);
    } // TransactionAutoComplete commits here if no exception was thrown

    public void LogAudit(string message) => _audit.Write(message);

    private readonly AccountRepository _accounts = new AccountRepository();
    private readonly AuditWriter _audit = new AuditWriter();
}
```

For the transaction to flow from the client, the binding must allow it. In `web.config`:

```xml
<bindings>
  <wsHttpBinding>
    <!-- basicHttpBinding cannot flow transactions; wsHttpBinding and netTcpBinding can -->
    <binding name="txBinding" transactionFlow="true" />
  </wsHttpBinding>
</bindings>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 3.0 to 3.5 | WCF arrives in 3.0. Contracts, instance modes, concurrency and transactions all exist. | "These settings have not changed since WCF started." |
| .NET Framework 4.0 to 4.8 | Simpler config with default endpoints. Throttling defaults now scale with the number of processors. 4.8 is the last version. | "We ran WCF on 4.6.1 in IIS. Most of our services were PerCall." |
| .NET Core 1.0 to .NET 10 | No WCF server. Client packages (`System.ServiceModel.Http` and others) let new apps call old WCF services. | "New .NET can call WCF, but it cannot host a WCF service on its own." |
| CoreWCF on modern .NET | An open-source port of the WCF server for modern .NET. It supports a subset of bindings and features. | "To move WCF services, we either port to CoreWCF or rewrite to Web API or gRPC." |

## Interview questions

### Q1. What are the contracts in WCF?

**Say this first:** WCF has service contracts, operation contracts, data contracts, fault contracts and message contracts. The service and operation contracts describe what the service does. The data contract describes the data, and the fault contract describes the errors.

<details>
<summary>Deeper answer</summary>

- `[ServiceContract]` on an interface makes it a service.
- `[OperationContract]` on a method exposes it. A method without it is not visible to clients.
- `[DataContract]` and `[DataMember]` mark a class and its members for the `DataContractSerializer`. It is opt-in: an unmarked property is not sent.
- `[FaultContract(typeof(T))]` lets you throw `FaultException<T>`. The client catches the same typed fault.
- `[MessageContract]` gives full control of the SOAP envelope, with `[MessageHeader]` and `[MessageBodyMember]`.

</details>

**Follow-ups:**
- What happens if you throw a normal exception from a WCF service?
- What is `[KnownType]` used for?

**Avoid saying:** "DataContract is required, or WCF cannot send a class." Since .NET 3.5 SP1, the serializer can send a plain public class without attributes. Attributes give you control.

### Q2. What are the instance modes, and which is the default?

**Say this first:** There are three: `PerCall`, `PerSession` and `Single`. `PerSession` is the default. `PerCall` creates a new object for every call, so it scales best and has no shared state.

<details>
<summary>Deeper answer</summary>

- **PerCall:** new object per call, disposed after it. Best for stateless services behind a load balancer.
- **PerSession:** one object per client proxy. It keeps fields between calls from the same client. It needs a binding with sessions, like `wsHttpBinding` or `netTcpBinding`. With `basicHttpBinding` it acts like PerCall.
- **Single:** one object for all clients, for the life of the host. Use it only for real shared state, and make it thread-safe.

A session ends when the client closes the proxy or the session times out. Clients that forget to close proxies keep sessions open and hit the session limit.

</details>

**Follow-ups:**
- Why does PerSession hurt scaling behind a load balancer?
- What is `SessionMode.Required`?

**Avoid saying:** "PerSession means one object per ASP.NET session." It is per client proxy, not per browser session.

### Q3. What is ConcurrencyMode, and when do you use Multiple?

**Say this first:** Concurrency mode says how many threads can run inside one service object at the same time. `Single` is the default and allows one thread. `Multiple` allows many, so you must lock shared data yourself.

<details>
<summary>Deeper answer</summary>

Concurrency matters only when one object gets more than one call at a time. With `PerCall`, each call has its own object, so concurrency mode rarely matters. With `Single` instance mode and `Multiple` concurrency, every request runs on one object in parallel. That is fast, but any field is a race condition. A **race condition** is a bug where the result depends on which thread runs first.

`Reentrant` allows one thread, but lets the thread leave the object to call a callback, and lets the callback come back in. Without it, a duplex callback to the same service would deadlock.

</details>

**Follow-ups:**
- Which combination did your project use, and why?
- What is a callback contract?

**Avoid saying:** "Multiple is always faster, so use it." It is only safe when the code is thread-safe.

### Q4. How do transactions work in WCF?

**Say this first:** You mark the operation with `TransactionFlow` so the client's transaction can travel to the service. You mark the method with `TransactionScopeRequired = true` so it runs inside a transaction. The binding must also have `transactionFlow="true"`.

<details>
<summary>Deeper answer</summary>

There are three parts:

1. **Contract:** `[TransactionFlow(TransactionFlowOption.Allowed)]` or `Mandatory` or `NotAllowed`.
2. **Behaviour:** `[OperationBehavior(TransactionScopeRequired = true, TransactionAutoComplete = true)]`. AutoComplete commits if the method ends without an exception.
3. **Binding:** `wsHttpBinding`, `netTcpBinding` or `netNamedPipeBinding` with `transactionFlow="true"`. `basicHttpBinding` cannot flow transactions.

When the transaction spans two databases or two services, it becomes a distributed transaction. The **MSDTC** (Microsoft Distributed Transaction Coordinator) service then manages it. The default isolation level is `Serializable`, which locks a lot. Many teams set `TransactionIsolationLevel = IsolationLevel.ReadCommitted` on `[ServiceBehavior]`.

</details>

**Follow-ups:**
- What is two-phase commit?
- How would you do the same in a microservice world without MSDTC? (saga or outbox pattern)

**Avoid saying:** "WCF transactions work with any binding." They do not work with `basicHttpBinding`.

### Q5. What is a one-way operation?

**Say this first:** A one-way operation has `IsOneWay = true`. The client sends the message and does not wait for a reply. It must return `void` and cannot return a fault to the client.

<details>
<summary>Deeper answer</summary>

Use it for fire-and-forget work, like audit logs. The client still waits until the message is handed to the transport. So a one-way call is not always instant. If the service throws, the client does not see the error.

</details>

**Follow-ups:**
- How is one-way different from an async call?
- What is a duplex service?

**Avoid saying:** "One-way means the call is guaranteed to be delivered." It gives no delivery guarantee without a reliable binding or a queue like MSMQ.

### Q6. How do you handle errors in a WCF service?

**Say this first:** Declare a fault contract and throw `FaultException<T>`. The client catches `FaultException<T>` and reads the typed detail. Never send raw exception details to clients in production.

<details>
<summary>Deeper answer</summary>

If the service throws a normal exception, the client gets a general fault with no detail. The channel may also go into the **Faulted** state, so the proxy cannot be used again. `includeExceptionDetailInFaults="true"` in `serviceDebug` sends full stack traces. Use it only in development. For one place to catch all errors, implement `IErrorHandler` and add it through a service behaviour.

</details>

**Follow-ups:**
- What does "the communication object cannot be used because it is in the Faulted state" mean?
- How do you close a WCF proxy safely?

**Avoid saying:** "Wrap the proxy in a using block." `Dispose` calls `Close`, which can throw on a faulted channel and hide the real error. Call `Close` in a try block and `Abort` in the catch.

### Q7. What is WCF throttling?

**Say this first:** Throttling limits how much load the service accepts at once. The `serviceThrottling` behaviour has three limits: `maxConcurrentCalls`, `maxConcurrentSessions` and `maxConcurrentInstances`. Extra calls wait in a queue.

<details>
<summary>Deeper answer</summary>

Since .NET Framework 4, the defaults grow with the number of processors. Old values from .NET 3.5 were very low and caused timeouts under load. If clients see timeouts but the server CPU is low, check throttling and unclosed sessions first.

```xml
<serviceBehaviors>
  <behavior>
    <serviceThrottling maxConcurrentCalls="200" maxConcurrentSessions="400" maxConcurrentInstances="600" />
  </behavior>
</serviceBehaviors>
```

</details>

**Follow-ups:**
- How do instance mode and throttling work together?
- How would you find a WCF bottleneck in production?

**Avoid saying:** "Set every limit to the maximum." That moves the bottleneck to the database or memory.

### Q8. How do you version a data contract without breaking old clients?

**Say this first:** Add new members only, and keep old names. New members should be optional. Implement `IExtensibleDataObject` so unknown fields from newer clients are kept, not lost.

<details>
<summary>Deeper answer</summary>

Removing a member, renaming it or changing its type breaks old clients. Making a new member `IsRequired = true` also breaks them. For big changes, publish a new contract with a new namespace, such as `http://company.com/transfer/v2`. Keep the old endpoint running until clients move.

</details>

**Follow-ups:**
- What does the `Order` property on `DataMember` do?
- How do you version a REST API instead?

**Avoid saying:** "Just update the WSDL and clients will adjust." Generated proxies do not change by themselves.

## Mistakes in real projects

1. **Fields in a Single or PerSession service with Multiple concurrency.** Users see each other's data. Fix: use PerCall, or lock shared data, or move state to a database.
2. **Proxies not closed.** Sessions pile up and new clients time out. Fix: call `Close` in `finally`, and `Abort` if the channel is faulted.
3. **Long transactions with Serializable isolation.** Tables lock and other calls wait. Fix: keep transactions short and use `ReadCommitted` when it is safe.
4. **Debug settings in production.** `includeExceptionDetailInFaults="true"` leaks stack traces. Fix: turn it off with a Release config transform.
5. **Breaking a data contract.** A renamed member makes old clients get null values with no error. Fix: only add optional members, or publish a v2 contract.

## Compare with

| | Instance mode | Concurrency mode |
| --- | --- | --- |
| Question it answers | How many service objects? | How many threads inside one object? |
| Values | PerCall, PerSession, Single | Single, Reentrant, Multiple |
| Default | PerSession | Single |
| Main risk | Shared state across users | Race conditions inside one object |

## Where I used this

- Which WCF bindings did your project use, and why that binding?
- Which instance mode did your services use? Did you ever change it after a bug?
- Did a transaction span two databases? Did you need MSDTC on the servers?
- Did you ever see a "Faulted state" error? How did you fix the proxy handling?

## Remember this

- Contracts: Service, Operation, Data, Fault, Message.
- Instance modes: PerCall, PerSession (default), Single. PerCall scales best.
- Concurrency modes: Single (default), Reentrant, Multiple. Multiple needs locks.
- Transactions need three things: `TransactionFlow`, `TransactionScopeRequired`, and a binding with `transactionFlow="true"`.
- Modern .NET cannot host WCF on its own. Use CoreWCF, or move to Web API or gRPC.
