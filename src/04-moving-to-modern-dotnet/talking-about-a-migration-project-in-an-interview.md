# Talking about a migration project in an interview

> Type: F · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

Interviewers in India often ask, "You work on .NET Framework. Have you worked on .NET Core?" or "Tell me about a migration you did." With about 6 years of experience, this question decides a lot. It shows if you can plan big changes, reduce risk and explain trade-offs. This page helps you answer it well, whether you did a full migration, part of one, or none yet.

## What they want to hear

The interviewer is not checking if you know every API. They want to see five things:

1. **Why.** You know the business reason, not only "new is better". For example: .NET Framework 4.6.1 lost support on April 26, 2022, Windows servers cost more, and the team wanted containers.
2. **A plan with low risk.** You moved in small steps, not one big rewrite. You can name the steps.
3. **Your own part.** You say "I" for your work and "we" for the team's work. They want to know what you did.
4. **Problems and fixes.** Every real migration has surprises. Naming two or three shows it was real.
5. **A measured result.** Response time, cost, release time or bugs, with a number if you can.

They also listen for honesty. If you did only part of the work, say so. A clear story about a small part beats a vague story about the whole thing.

Three cases, and what to do in each:

| Your situation | What to say |
| --- | --- |
| You did a full migration | Tell the full STAR story below. |
| You did part of it, like moving a library or upgrading 4.6.1 to 4.8 | Tell that part with STAR. Then say how you would do the rest. |
| You have not migrated yet | Say so in one line. Then explain how you would plan it for your current app, step by step. Mention any Core work you did on your own. |

## Answer shape (STAR)

Keep the full answer to about 2 minutes. Spend most of the time on Action.

| Part | What to cover | How long |
| --- | --- | --- |
| **S**ituation | The app, its size, the old stack, and the problem | 2 or 3 sentences |
| **T**ask | What you had to do, and the limits: no downtime, a deadline, a small team | 1 or 2 sentences |
| **A**ction | The plan, the order of steps, what **you** did, two problems and how you fixed them | 6 to 10 sentences |
| **R**esult | Numbers, and one thing you learned | 2 or 3 sentences |

A good order for the Action part of a .NET migration:

1. Assessment: what blocks the move (`System.Web`, WCF, WebForms, old NuGet packages).
2. First safe step: upgrade to .NET Framework 4.8.
3. Shared code: move libraries to .NET Standard 2.0, or multi-target them.
4. Side by side: a new ASP.NET Core app in front, with YARP sending old routes to the old app.
5. Move the API first, then pages, then the data layer.
6. Config and secrets: `web.config` to `appsettings.json` and Azure Key Vault.
7. Pipeline and release: Azure DevOps, deployment slots, monitoring in Application Insights.

Each step has its own page in this part:

- [Why teams move](why-teams-move-to-modern-dotnet.md)
- [First safe step: 4.6.1 to 4.8](first-safe-step-4-6-1-to-4-8.md)
- [What does not move as is](what-does-not-move-as-is.md)
- [Migration strategies](migration-strategies-rewrite-side-by-side-strangler-fig.md)
- [.NET Standard and multi-targeting](dotnet-standard-and-multi-targeting.md)
- [Upgrade tools and a checklist](upgrade-tools-and-a-step-by-step-checklist.md)
- [MVC 5 to ASP.NET Core MVC](mvc-5-to-aspdotnet-core-mvc.md)
- [Web API 2 to ASP.NET Core Web API](web-api-2-to-aspdotnet-core-web-api.md)
- [EF6 to EF Core](ef6-to-ef-core.md)
- [web.config to appsettings.json](web-config-to-appsettings-json-and-options.md)

## Sample answer

This sample is for a full stack developer with about 6 years in .NET and Angular. The numbers are examples. Use only what is true for you, and use your own numbers.

**The 30-second version.** Use this when the interviewer asks a quick "Have you done a migration?":

> "Yes. Our order management app was ASP.NET MVC 5 and Web API 2 on .NET Framework 4.6.1, with an Angular front end and SQL Server. We moved it to ASP.NET Core on Azure App Service in small steps over about seven months. I led the API move and the EF6 to EF Core work. Response time dropped by about half, and we went from monthly releases to weekly ones."

**The full STAR version.** Use this when they say "Tell me about it" or "Walk me through it":

> **Situation.** "I worked on an order management system for a distribution company. It had an MVC 5 admin site, a Web API 2 backend for the Angular app, and SQL Server. It ran on .NET Framework 4.6.1 on four Windows VMs in Azure. 4.6.1 was already out of support. Releases took a full evening because we deployed to IIS by hand."

> **Task.** "The goal was to move to ASP.NET Core on Azure App Service without downtime. The business could not stop feature work, so we had to migrate while still shipping. I was one of four developers. I owned the Web API and the data layer."

> **Action.** "First we upgraded from 4.6.1 to 4.8. It was a low-risk step that gave us better support for .NET Standard libraries. Then I moved our business logic and DTOs into class libraries that targeted both net48 and the new .NET version. That way the old and new apps used the same code.
>
> Next we created a new ASP.NET Core app with YARP in front. YARP sent every route we had not moved yet to the old app. I moved the Web API first, controller by controller. Before each move, I wrote integration tests that called the old and new endpoints and compared the JSON.
>
> Those tests caught our biggest problem early. ASP.NET Core returns camelCase JSON, and our Angular models used PascalCase. We updated the Angular models instead of hiding it with a setting.
>
> For data, we kept EF6 at first, because EF 6.4 runs on modern .NET. Once the API was stable, I moved to EF Core. The main issue was lazy loading, which is off in EF Core. I added Include calls where needed, and I removed two N+1 queries we found on the way. I created a baseline migration for the existing SQL Server database, so EF Core did not try to recreate tables.
>
> Finally, settings moved from web.config transforms to appsettings.json, with secrets in Azure Key Vault. We built a YAML pipeline in Azure DevOps that builds once and deploys to Dev, QA and Production, using a staging slot and a swap."

> **Result.** "We finished in about seven months, in 14 small releases, with no downtime. The p95 response time of the main order API went from about 1.8 seconds to about 700 milliseconds. Hosting cost dropped by about 30% after we removed the VMs. Releases became a 15-minute pipeline run, so we moved to weekly releases. Later, upgrading to the next LTS version of .NET took only a few days. What I learned: compare old and new responses with tests before you move anything."

**If you have not done a migration yet.** Be honest, then show that you can plan one:

> "Not a full one yet. Our current app is MVC 5 and Web API 2 on .NET Framework 4.6.1. But I have studied what a move would need. I also built a small ASP.NET Core API with EF Core on my own to learn it. For our app, I would first upgrade to 4.8. Then I would move shared code into .NET Standard libraries. Then I would put a new ASP.NET Core app in front with YARP. I would move the Web API first, because the Angular app only depends on its contract. I would keep EF6 at first and move to EF Core later. The hard parts in our app would be HttpContext.Current in service classes, session use, and a few WCF calls."

## Your story (fill in)

Write your answer here, then say it out loud three times. Keep it under 2 minutes.

**Situation**
- The app was: ____________ (what it does, who uses it)
- The old stack was: ____________ (MVC 5, Web API 2, WebForms, WCF, EF6, .NET Framework version)
- It ran on: ____________ (IIS on VMs, on-premises servers, Azure)
- The problem was: ____________ (end of support, slow releases, cost, scaling, security audit)

**Task**
- We had to: ____________
- The limits were: ____________ (no downtime, deadline, team size, keep shipping features)
- My role was: ____________ (what I owned)

**Action**
- First step: ____________ (assessment, 4.8 upgrade)
- How we moved code: ____________ (side by side with YARP, rewrite, one service at a time)
- What I did myself: ____________
- Problem 1 and fix: ____________
- Problem 2 and fix: ____________
- How we tested: ____________
- How we released: ____________ (Azure DevOps pipeline, slots, feature flags)

**Result**
- Number 1: ____________ (response time, cost, release time, error rate)
- Number 2: ____________
- What I learned: ____________

**If you did not migrate:** fill in "How I would plan it for my current app", using the same Action list.

## Follow-ups

These are the questions that usually come next. Prepare one or two sentences for each.

1. **Why did the business agree to this?** Name the business reasons: end of support and security, hosting cost, release speed, hiring. Avoid "because Core is new".
2. **Why not rewrite everything from scratch?** A rewrite freezes features for months and has high risk. Moving step by step lets you release value and roll back one part at a time.
3. **What was the hardest part?** Pick one real thing. Good examples: `HttpContext.Current` in old services, shared login between two apps, JSON changes, or lazy loading.
4. **How did the old and new apps share login?** Options: a shared auth cookie, Microsoft's System.Web adapters, or moving both to Microsoft Entra ID with tokens.
5. **What about WebForms pages or WCF services?** WebForms does not run on ASP.NET Core, so those pages need a rewrite, often in Razor Pages, MVC or Angular. For WCF servers, CoreWCF is an option, or you move clients to REST or gRPC.
6. **How did you avoid downtime?** Side-by-side apps with a proxy, Azure App Service deployment slots with a swap, and database changes that work with both old and new code.
7. **How did you test?** Integration tests that compare old and new responses, unit tests for moved logic, and a smoke test in the pipeline after each deploy.
8. **How did you handle the database?** Kept the same SQL Server database. Kept EF6 first, then moved to EF Core with a baseline migration. Ran migration scripts from the Azure DevOps release, not at app start.
9. **Which .NET version did you target, and why?** The current LTS version at that time, because it has three years of support. Then say that later upgrades between modern versions are small.
10. **How long did it take, and how big was the team?** Give real numbers. If you do not know exactly, say "about".
11. **What would you do differently?** One honest point: "I would set up the response comparison tests even earlier" or "I would move config to Key Vault first".
12. **How did you measure the result?** Application Insights or another monitoring tool: response time, error rate, CPU, and cost from Azure Cost Management.

## Answers to avoid

- **"We just changed the target framework."** Web apps cannot move that way. It sounds like you did not do the work.
- **"I did everything."** Interviewers do not believe it. Say clearly which parts were yours and which were the team's.
- **"We did it all in one big release, and it went perfectly."** It sounds untrue, and a big-bang release is a risky plan. Name a real problem and how you fixed it.
- **"Our app is on .NET Framework, so I don't know .NET Core."** Say what you do know and what you have built to learn it. The ideas carry over: controllers, DI, EF, LINQ.
- **"I migrated our app" when you did not.** Follow-up questions will show the gap in two minutes. Talk about the part you did, or how you would plan it.
- **"No numbers, only feelings."** "It got faster" is weak. "The p95 time went from 1.8 seconds to 700 milliseconds" is strong.
- **"Microsoft stopped supporting .NET Framework."** Not exactly. .NET Framework 4.8 is still supported as part of Windows. Older versions like 4.6.1 lost support. But .NET Framework gets no new features, which is a strong reason to move.
- **A long list of tool names with no story.** "YARP, CoreWCF, Upgrade Assistant, Key Vault..." means little without the why and the result.
