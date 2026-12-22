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

## Remember this

- 4.6.1 is out of support.
- 4.8 is the normal target for Framework apps.
- TLS: prefer the operating system default.
- Upgrade, test, stage, keep a rollback.
- C# stays at 7.3 by default.
