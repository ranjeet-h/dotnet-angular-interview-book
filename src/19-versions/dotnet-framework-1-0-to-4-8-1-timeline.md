# .NET Framework 1.0 to 4.8.1 timeline

> Type: Guide · Checked on: 2026-12-22

## In one line

.NET Framework is the Windows-only .NET that started in 2002 and ends at version 4.8.1.

## Release facts

| Version | Year | Runtime (CLR) | Headline |
| --- | --- | --- | --- |
| 1.0 | 2002 | 1.0 | First release, ASP.NET Web Forms, ADO.NET |
| 1.1 | 2003 | 1.1 | Improvements and fixes |
| 2.0 | 2005 | 2.0 | Generics, master pages, membership |
| 3.0 | 2006 | 2.0 | WCF, WPF, Workflow Foundation |
| 3.5 | 2007 | 2.0 | LINQ, C# 3 |
| 4.0 | 2010 | 4 | New runtime, Task Parallel Library, `dynamic` |
| 4.5 | 2012 | 4 | `async` and `await`, `HttpClient` in the box |
| 4.6 to 4.6.2 | 2015 to 2016 | 4 | New JIT compiler (RyuJIT), long paths in 4.6.2 |
| 4.7 to 4.7.2 | 2017 to 2018 | 4 | Better .NET Standard 2.0 support |
| 4.8 | 2019 | 4 | Last big release |
| 4.8.1 | 2022 | 4 | Arm64 support |

Support dates that matter:

| Version | Support ended or ends |
| --- | --- |
| 4.5.2, 4.6, 4.6.1 | April 26, 2022 |
| 4.6.2 | January 12, 2027 |
| 3.5 SP1 | January 9, 2029 |
| 4.7 to 4.8.1 | No end date listed; follows Windows |

## What changed that matters

- **The CLR** is the engine that runs your code. Versions 2.0, 3.0 and 3.5 all use CLR 2.0.
- **3.0 and 3.5 added libraries** on top of CLR 2.0. That is why the version numbers look confusing.
- **4.x versions are in-place updates.** Installing 4.8 replaces 4.6.1 on the machine. They do not sit side by side.
- **3.5 and 4.x can sit side by side**, because they use different runtimes.
- **4.8.x is the end of the line.** New features go to .NET (Core). Framework still gets security fixes with Windows.

### Code from three eras

The same task shows how far the language and libraries came.

```csharp
// .NET 1.1: no generics, so casts are needed
ArrayList ids = new ArrayList();
ids.Add(10);
int first = (int)ids[0];          // unboxing; fails at run time if wrong

// .NET 2.0: generics
List<int> numbers = new List<int>();
numbers.Add(10);

// .NET 3.5: LINQ
var big = numbers.Where(n => n > 5).ToList();

// .NET 4.5: async, no thread waits for the reply
string json = await new HttpClient().GetStringAsync(url);
```

### Why the history still matters in interviews

- A job advert may say "3.5 and 4.x". These are two different runtimes on one server.
- An IIS application pool shows "v2.0" or "v4.0". That is the CLR version, not the Framework version.
- Old WCF, Workflow and Web Forms code comes from the 3.0 and 4.x years.
- Support dates drive upgrade budgets, so managers ask about them.

### Upgrade points

- Move 4.6.1 apps to 4.8 first. It is the smallest safe step.
- Then decide about modern .NET, project by project.
- See [the first safe step](../04-moving-to-modern-dotnet/first-safe-step-4-6-1-to-4-8.md).

## What interviewers ask

### Q1. What is the difference between the Framework version and the CLR version?

**Say this first:** The CLR is the runtime engine. The Framework is the CLR plus libraries. So .NET Framework 3.5 still runs on CLR 2.0.

<details>
<summary>Deeper answer</summary>

There are only four CLR versions in the Framework line: 1.0, 1.1, 2.0 and 4. All 4.x releases update the same CLR 4 in place.

</details>

**Follow-ups:**
- What does "in-place update" mean for your app?

### Q2. If a server has 4.8, will an app built for 4.6.1 run?

**Say this first:** Yes, in almost all cases. 4.8 replaces 4.6.1 and is built to stay compatible. I would still test it.

<details>
<summary>Deeper answer</summary>

Some behaviour changes are switched on by the target version in `web.config`. An app can keep old behaviour until you change `targetFramework`. Test TLS, serialization and cryptography with care.

</details>

**Follow-ups:**
- What changes when you change the target version?

### Q3. How do you find the installed 4.x version on a server?

**Say this first:** I read the `Release` value in the registry under the .NET 4 `Full` key. Each version has a known number.

<details>
<summary>Deeper answer</summary>

```powershell
(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full').Release
# 528040 or higher means .NET Framework 4.8 or later
```

</details>

### Q4. Why does IIS show v4.0 when 4.8 is installed?

**Say this first:** The application pool picks a CLR version. All 4.x releases use CLR 4.

<details>
<summary>Deeper answer</summary>

The choices you will see are "v2.0", "v4.0" and "No Managed Code". ASP.NET Core apps use "No Managed Code". See [IIS app pools](../03-classic-dotnet-framework/iis-app-pools-pipelines-modules-and-handlers.md).

</details>

**Follow-ups:**
- What happens if two apps need different CLR versions?

### Q5. Is .NET Framework 4.8 going away soon?

**Say this first:** No end date is listed. It is part of Windows and gets security fixes with Windows.

<details>
<summary>Deeper answer</summary>

It gets no new features. New libraries often drop it, so the cost of staying grows over time.

</details>

**Follow-ups:**
- How would you explain that cost to a manager?

**Avoid saying:** "Microsoft has stopped supporting the whole Framework." Only old versions have ended.

### Q6. What arrived in .NET Framework 3.0?

**Say this first:** WCF for services, WPF for desktop screens, and Workflow Foundation. It still ran on CLR 2.0.

<details>
<summary>Deeper answer</summary>

Many banking and insurance systems still use WCF. See [WCF basics](../03-classic-dotnet-framework/wcf-basics-address-binding-contract.md).

</details>

**Follow-ups:**
- What would you use for a new service?

### Q7. Why is 4.6.2 worth knowing right now?

**Say this first:** Its support ends on January 12, 2027. That is very close, so apps on it should move to 4.8.

<details>
<summary>Deeper answer</summary>

Moving within 4.x is usually a small change. Still test TLS, sign-in and serialization.

</details>

**Follow-ups:**
- How would you find apps that still target it?

## Common mistakes

- Mixing up the CLR version and the Framework version.
- Saying 4.6.1 and 4.8 can be installed side by side.
- Saying 3.5 has ended. Version 3.5 SP1 is supported until January 2029.
- Calling .NET 5 "Framework 5".
- Guessing the installed version from the project file. Check the server.

## Remember this

- 2002 to 2022: versions 1.0 to 4.8.1.
- 2.0 gave generics, 3.5 gave LINQ, 4.5 gave `async`.
- 4.x updates replace each other.
- 4.6.1 support ended on April 26, 2022.
- 4.8.1 is the last line; new work goes to modern .NET.
