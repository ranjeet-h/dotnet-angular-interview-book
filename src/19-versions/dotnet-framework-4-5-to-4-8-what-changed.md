# .NET Framework 4.5 to 4.8: what changed

> Type: Guide · Checked on: 2026-12-22

## In one line

The 4.x releases added small but useful things, and upgrading from 4.6.1 to 4.8 is usually low risk.

## Release facts

| Version | Year | Support |
| --- | --- | --- |
| 4.5 and 4.5.1 | 2012, 2013 | Ended January 2016 |
| 4.5.2, 4.6, 4.6.1 | 2014, 2015 | Ended April 26, 2022 |
| 4.6.2 | 2016 | Ends January 12, 2027 |
| 4.7, 4.7.1, 4.7.2 | 2017, 2018 | No end date listed |
| 4.8 | 2019 | No end date listed |
| 4.8.1 | 2022 | No end date listed |

## What changed that matters

| Version | Features to remember |
| --- | --- |
| 4.5 | `async`/`await`, `HttpClient`, `IReadOnlyList<T>` |
| 4.5.1 and 4.5.2 | Debugging and performance fixes, `HostingEnvironment.QueueBackgroundWorkItem` in 4.5.2 |
| 4.6 | RyuJIT compiler, `Task.CompletedTask`, `Array.Empty<T>()`, `AsyncLocal<T>` |
| 4.6.1 | More certificate (ECDSA) support, SQL connection fixes |
| 4.6.2 | Long file paths, more cryptography support |
| 4.7 | Built-in `ValueTuple`, TLS settings can follow the operating system |
| 4.7.1 | Built-in .NET Standard 2.0 support |
| 4.7.2 | Dependency injection hooks in ASP.NET Web Forms, `SameSite` cookies |
| 4.8 | Antimalware scanning of loaded code, better high-DPI for desktop apps |

For your project on 4.6.1:

- Support has ended, so move to 4.8.
- Change the target in the `.csproj` file and in `web.config`.

```xml
<system.web>
  <!-- Turns on the newer ASP.NET behaviour for this app -->
  <compilation targetFramework="4.8" />
  <httpRuntime targetFramework="4.8" />
</system.web>
```

### Code you gain by moving up

```csharp
// 4.6 and later: no new task object for a finished method
public Task SaveAsync() => Task.CompletedTask;

// 4.6 and later: no new empty array each time
var none = Array.Empty<string>();

// 4.6 and later: a value that follows the async call chain
private static readonly AsyncLocal<string> CorrelationId = new AsyncLocal<string>();
```

**Why `AsyncLocal<T>` matters.** After `await`, code may continue on another thread. A `[ThreadStatic]` value is then lost. `AsyncLocal<T>` travels with the call.

**Background work in 4.5.2** lets ASP.NET know about a short job, so it can wait during a recycle.

```csharp
HostingEnvironment.QueueBackgroundWorkItem(async token =>
{
    await SendWelcomeMailAsync(userId, token);
});
```

This is not a queue you can trust for important work. The job is lost if the process dies.

### A safe test plan for the upgrade

1. List every app, its target version and its server.
2. Run the tests on 4.6.1 and save the results.
3. Change the target to 4.8 and rebuild.
4. Compare outbound calls, date and number formats, and signed or encrypted data.
5. Release to one server first and watch errors.

## What interviewers ask

### Q1. How would you move an app from 4.6.1 to 4.8?

**Say this first:** I install the 4.8 developer pack, change the target version, and rebuild. Then I test, deploy to a staging server, and watch logs.

<details>
<summary>Deeper answer</summary>

1. Check that every server has 4.8 or can install it.
2. Change `TargetFrameworkVersion` in each project.
3. Update `web.config` values.
4. Update NuGet packages one group at a time.
5. Test sign-in, outbound HTTPS calls, serialization and reports.
6. Keep a rollback plan.

</details>

**Follow-ups:**
- What can break?

**Avoid saying:** "Just change the version." You still need testing.

### Q2. Why did some apps fail to call APIs that need TLS 1.2?

**Say this first:** Old target versions could pick an old TLS version by default. Targeting 4.7 or later lets the operating system choose.

<details>
<summary>Deeper answer</summary>

A common old fix was setting `ServicePointManager.SecurityProtocol` to TLS 1.2 in code. The better fix is to upgrade and remove the hard-coded value. Then new TLS versions work without a code change.

</details>

### Q3. Does upgrading to 4.8 give you new C# features?

**Say this first:** No, not by itself. .NET Framework projects use C# 7.3 by default.

<details>
<summary>Deeper answer</summary>

Newer C# features may need runtime support that the Framework does not have. Do not change `LangVersion` by hand in a team project.

</details>

### Q4. What is the difference between `targetFramework` in `compilation` and in `httpRuntime`?

**Say this first:** `compilation` sets what the pages are compiled against. `httpRuntime` sets which run-time behaviour ASP.NET uses.

<details>
<summary>Deeper answer</summary>

If `httpRuntime` has no target, ASP.NET keeps old quirks behaviour. Set both to the same version and test.

</details>

**Follow-ups:**
- What is quirks behaviour?

### Q5. Why is `QueueBackgroundWorkItem` not enough for payments?

**Say this first:** The job lives in memory. An app pool recycle or crash can lose it.

<details>
<summary>Deeper answer</summary>

Use a durable queue or a job library with storage. Make the job safe to run twice. See [Windows services and jobs](../03-classic-dotnet-framework/windows-services-and-scheduled-jobs.md).

</details>

**Follow-ups:**
- How do you make a job idempotent?

**Avoid saying:** "`Task.Run` is fine for it." ASP.NET does not know about that work.

### Q6. What could break when you move from 4.6.1 to 4.8?

**Say this first:** Usually little. I check TLS settings, cryptography defaults, third-party libraries and anything that relied on a bug.

<details>
<summary>Deeper answer</summary>

Microsoft publishes compatibility notes per target version. Read those for each step between 4.6.1 and 4.8.

</details>

**Follow-ups:**
- How would you prove the upgrade is safe?

### Q7. What is binding redirect trouble?

**Say this first:** Two libraries ask for different versions of one package. A redirect in `web.config` points both to one version.

<details>
<summary>Deeper answer</summary>

The typical error says it could not load a file or assembly. Upgrades often cause it. Update related packages together and regenerate the redirects.

</details>

**Follow-ups:**
- How do you find which version was loaded?

## Common mistakes

- Changing only the `.csproj` and leaving `web.config` on the old target.
- Testing on a developer PC that has a newer runtime than the server.
- Keeping a hard-coded TLS 1.0 or 1.1 setting.
- Upgrading all NuGet packages at once, so no one knows what broke.
- Treating an upgrade to 4.8 as a move to modern .NET.

## Remember this

- 4.6.1 is out of support.
- 4.8 is the normal target for Framework apps.
- TLS: prefer the operating system default.
- Upgrade, test, stage, keep a rollback.
- C# stays at 7.3 by default.
