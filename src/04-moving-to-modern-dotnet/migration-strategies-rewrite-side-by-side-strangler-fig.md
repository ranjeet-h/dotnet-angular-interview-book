# Migration strategies: rewrite, side by side, strangler fig

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your company has a big ASP.NET MVC 5 app with an Angular front end. It has 200 controllers and serves customers every day. The business wants it on .NET 10, but it cannot stop new features for a year.

One team says, "Let us rewrite it from scratch." Another says, "Let us move it piece by piece." Both sound fine in a meeting. The wrong choice can waste a year. Interviewers ask this to test your judgment, especially for senior and lead roles.

## The idea in plain words

Think of a city building a new flyover over a busy road. The city does not close the road for two years. Traffic police stand at the junction and send cars to the old road. When one section of the flyover opens, the police send those cars up the flyover. Section by section, traffic moves. At the end, the old road is closed.

- The old road is your **old .NET Framework app**.
- The flyover is the **new .NET 10 app**.
- The traffic police at the junction are the **reverse proxy**. A **reverse proxy** is a server that takes every request and forwards it to the right backend app.
- Opening one section is **moving one feature or route**.

This is the **strangler fig** pattern. It is named after a fig plant that grows around an old tree until the tree is no longer needed. You build the new system around the old one, move one part at a time, and remove the old one at the end.

## How it works

There are four main strategies. Know all four and when to use each.

1. **Big-bang rewrite.** You build a new app from scratch. On one day, you switch all users to it. Simple to explain, but risky. The old app keeps changing while you rewrite, so you chase a moving target.
2. **In-place upgrade.** You convert the existing projects one by one, from the bottom up. Shared libraries go first. The web project goes last. Users see one switch at the end. Good for small and medium apps with few blockers.
3. **Side by side.** You build a new app next to the old one. Each app owns some areas, such as `/admin` in the new app and the rest in the old app. Both use the same database. Users may move between them.
4. **Strangler fig.** A side-by-side approach with one front door. A reverse proxy sits in front. It sends moved routes to the new app and everything else to the old app. You move route by route, until the old app has nothing left.

In Microsoft's guidance for ASP.NET to ASP.NET Core, the new ASP.NET Core app is the front door. It uses **YARP** (Yet Another Reverse Proxy), a Microsoft reverse proxy library for .NET. Any route the new app does not handle, YARP forwards to the old app.

```mermaid
flowchart LR
    U[Browser or Angular app] --> N[New ASP.NET Core app on .NET 10]
    N -->|moved routes: /api/orders, /api/invoices| NC[New controllers]
    N -->|all other routes, via YARP| O[Old MVC 5 app on .NET Framework 4.8]
    NC --> DB[(SQL Server)]
    O --> DB
```

The steps for a strangler fig migration:

1. **Put the front door in place.** Create an empty ASP.NET Core app with YARP. It forwards every request to the old app. Deploy it. Users see no change.
2. **Share login and session.** Both apps must know who the user is. Microsoft's **System.Web adapters** can share session and authentication between the apps. A shared identity provider, such as Microsoft Entra ID, also works.
3. **Move one small route.** Pick a low-risk feature, like a read-only report API. Build it in the new app. The new app now handles that route itself.
4. **Repeat.** Move route by route. Each move is a small release with its own rollback.
5. **Remove the old app.** When no traffic reaches it, switch it off.

## Code you would write at work

The new ASP.NET Core app, with YARP as the fallback. The package is `Yarp.ReverseProxy`:

```csharp
// Program.cs, .NET 8 and later
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllers();
builder.Services.AddReverseProxy()
    .LoadFromConfig(builder.Configuration.GetSection("ReverseProxy")); // routes live in config

var app = builder.Build();

app.MapControllers();    // routes already moved to .NET 10 are handled here
app.MapReverseProxy();   // everything else is forwarded to the old app
app.Run();
```

The YARP settings in `appsettings.json`. One catch-all route sends unknown paths to the old app:

```json
{
  "ReverseProxy": {
    "Routes": {
      "legacy": {
        "ClusterId": "legacyApp",
        "Order": 1000,
        "Match": { "Path": "{**catch-all}" }
      }
    },
    "Clusters": {
      "legacyApp": {
        "Destinations": {
          "old": { "Address": "https://billing-legacy.azurewebsites.net/" }
        }
      }
    }
  }
}
```

The high `Order` value makes the catch-all route the last choice. So a moved controller route, like `/api/orders`, always wins.

Moving one route is now a small change. You add the new controller, and the proxy stops sending that path to the old app:

```csharp
// New code on .NET 10. The old OrdersController in MVC 5 stays until this one is proven.
[ApiController]
[Route("api/orders")]
public class OrdersController(IOrderService orders) : ControllerBase
{
    [HttpGet("{id:int}")]
    public async Task<IActionResult> Get(int id) =>
        await orders.FindAsync(id) is { } order ? Ok(order) : NotFound();
}
```

On Azure, you can also put the front door outside the apps. **Azure Front Door** or **Application Gateway** can route by path, such as `/api/orders/*` to the new App Service and `/*` to the old one. On-premises IIS can do the same with URL Rewrite and Application Request Routing (ARR).

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x era | No YARP. Teams used IIS URL Rewrite with ARR, or a hardware load balancer, to split traffic. | "Before YARP, we split traffic with IIS ARR rules by path." |
| .NET Core 3.1 to .NET 5 | YARP released by Microsoft in 2021. ASP.NET Core can be the front door. | "YARP let the new app forward unknown routes to the old one." |
| .NET 6 to .NET 8 | Microsoft publishes incremental migration guidance with YARP and the System.Web adapters for shared session and auth. | "We followed Microsoft's incremental migration approach: new app in front, old app behind YARP." |
| .NET 10 and later | Same pattern. Target the current LTS for the new app. | "Our new app targets .NET 10 LTS, and the old app stays on 4.8 until it is empty." |
| Azure | Front Door and Application Gateway can route by path, outside the app code. | "On Azure, we used Front Door path rules, so neither app needed proxy code." |

## Interview questions

### Q1. What strategies can you use to move a .NET Framework app to modern .NET?

**Say this first:** Four main ones: a big-bang rewrite, an in-place upgrade project by project, side by side, and the strangler fig pattern. For a big live app, I prefer strangler fig, because it moves one part at a time and each step can be rolled back.

<details>
<summary>Deeper answer</summary>

- **Rewrite:** clean code, but high risk and no value until the end.
- **In-place upgrade:** good for small and medium apps with no WebForms or WCF hosting.
- **Side by side:** new areas in a new app, old areas stay. Needs shared login and database.
- **Strangler fig:** side by side with one front door that routes each request. The old app shrinks over time.

I choose by app size, number of blockers, how much the business can freeze features, and team size.

</details>

**Follow-ups:**
- Which one did you use, and why?
- What would make you choose a full rewrite?

**Avoid saying:** "Rewrite is always cleaner, so it is best." Clean code that ships in two years is often worse than steady progress.

### Q2. What is the strangler fig pattern?

**Say this first:** You put a front door, like a reverse proxy, in front of the old app. Then you build new features and move old ones into a new app, one route at a time. The proxy sends moved routes to the new app and the rest to the old app, until the old app can be removed.

<details>
<summary>Deeper answer</summary>

The name comes from a fig plant that grows around a tree and slowly replaces it. Martin Fowler made the term popular for software.

Benefits:

- Users never see one big risky switch.
- The team delivers value after the first moved route.
- Each move is small, with a simple rollback: send that route back to the old app.

Costs:

- Two apps run at the same time, so hosting costs more for a while.
- Login, session and the database must be shared.
- The team must finish the job, or you keep two apps forever.

</details>

**Follow-ups:**
- What is the front door in your design?
- How do you know when to switch off the old app?

**Avoid saying:** "It means wrapping old code in new classes." That is the adapter pattern, not strangler fig.

### Q3. How would you build a strangler fig for MVC 5 to ASP.NET Core?

**Say this first:** I create a new ASP.NET Core app and make it the front door, with YARP as a fallback. Routes I have moved are handled by new controllers. Every other request goes through YARP to the old MVC 5 app.

<details>
<summary>Deeper answer</summary>

1. Move the old app to .NET Framework 4.8 first, so it is supported while it waits.
2. Create the new app on .NET 10 with `Yarp.ReverseProxy`. Add a catch-all route to the old app with a high `Order`.
3. Deploy the new app in front. Point DNS or Azure Front Door at it. Nothing changes for users yet.
4. Share auth. Use the System.Web adapters for remote authentication and session, or move both apps to Microsoft Entra ID tokens.
5. Move controllers one by one. Start with read-only APIs, then simple forms, then complex flows.
6. Watch logs and Application Insights after each move. Check response times and errors.
7. When the old app gets no traffic, remove the catch-all route and shut it down.

</details>

**Follow-ups:**
- Why is the new app the front door and not the old one?
- How do you share static files and the Angular build?

**Avoid saying:** "We put YARP inside the old .NET Framework app." YARP runs on ASP.NET Core, not on .NET Framework.

### Q4. Why are big-bang rewrites risky, and when is a rewrite right?

**Say this first:** They are risky because the business gets no value until the end, and the old app keeps changing while you rewrite. Hidden rules in old code get lost. A rewrite is right when the app is small, or when the old design cannot meet a new need.

<details>
<summary>Deeper answer</summary>

Common problems with big rewrites:

- **Moving target:** new features go into the old app, so the rewrite never catches up.
- **Lost rules:** old code holds business rules nobody wrote down.
- **One big switch:** if the new app fails on launch day, everyone is affected.

A rewrite makes sense for a small app with a few screens. It also fits when the business process is changing anyway, or a WebForms screen will be redesigned. Even then, I would rewrite one module at a time behind a proxy.

</details>

**Follow-ups:**
- How do you capture the hidden rules in old code? (Tests on the old app first.)
- How do you stop new features going into the old app?

**Avoid saying:** "Old code is bad, so we should throw it away." Old code holds years of fixed bugs.

### Q5. How do the old and new apps share login and session?

**Say this first:** There are three common ways. Use Microsoft's System.Web adapters for remote authentication and session. Move both apps to a shared identity provider, like Microsoft Entra ID with tokens. Or store shared data in a common store like Redis or SQL Server instead of in-process session.

<details>
<summary>Deeper answer</summary>

- **System.Web adapters, remote mode:** the new app asks the old app who the user is and reads its session over a secure call. Little change to the old app.
- **Shared identity provider:** both apps trust the same tokens. Best long term, but changes the old app's login code.
- **Avoid session where you can:** put shared state in the database or a cache, keyed by user ID.

For an Angular front end that sends a JWT, this is easier. Both APIs validate the same token from the same issuer.

</details>

**Follow-ups:**
- What is a JWT, and how does the API validate it?
- What happens to in-process session when you have two apps?

**Avoid saying:** "Users can log in twice." That is a poor user experience and is not needed.

### Q6. How do you handle the database when two apps run side by side?

**Say this first:** Both apps use the same SQL Server database. Only one side owns schema changes, usually through one set of migrations. Both apps must work with the current schema, so changes are made in a backward-compatible way.

<details>
<summary>Deeper answer</summary>

- **One owner for schema:** if the old app uses EF6 migrations and the new app uses EF Core, pick one to run migrations. Mixing both breaks the migration history.
- **Expand and contract:** first add new columns or tables (expand). Move both apps to use them. Then remove the old ones (contract). This keeps both apps working at every step.
- **Data access per feature:** when a feature moves, its queries move with it. Do not let both apps write the same data with different rules.

</details>

**Follow-ups:**
- Can EF6 and EF Core use the same database at the same time? (Yes, if only one runs migrations.)
- What is a backward-compatible schema change?

**Avoid saying:** "We make a copy of the database for the new app." Two copies get out of sync quickly.

### Q7. How do you choose which part to move first?

**Say this first:** I start with something small, low-risk and well tested, such as a read-only API. That proves the setup: proxy, auth, logging and deployment. Then I move the parts with the most change or the most value.

<details>
<summary>Deeper answer</summary>

I score each area on four points:

1. **Risk:** how many users and how much money it touches.
2. **Change rate:** how often the business changes it. Moving it early stops new code going into the old app.
3. **Blockers:** does it use WebForms, WCF hosting or `System.Web` deep inside?
4. **Tests:** can we prove it behaves the same after the move?

Payment and checkout flows usually move late, after the team has practice.

</details>

**Follow-ups:**
- What if the most-changed area is also the riskiest?
- How do you prove the moved route behaves the same?

**Avoid saying:** "We start with the hardest part to get it out of the way." If that fails, the whole project loses trust.

### Q8. How do you roll back a moved route?

**Say this first:** In a strangler fig setup, rollback is a routing change. I send the route back to the old app, by config or a feature flag. The old code stays until the new route is proven in production.

<details>
<summary>Deeper answer</summary>

- **Keep old code for a while.** Do not delete the old controller in the same release.
- **Use a feature flag.** Azure App Configuration feature flags can switch a route between old and new without a deploy.
- **Use deployment slots.** Deploy the new app to a staging slot in Azure App Service, test, then swap. A swap back is the rollback.
- **Watch for two weeks.** Compare errors and response times in Application Insights before you delete old code.

</details>

**Follow-ups:**
- What is a feature flag?
- How do you roll back a database change? (Usually you do not. You use expand and contract.)

**Avoid saying:** "We restore the old server from backup." That is slow and loses data.

## Mistakes in real projects

1. **Starting a rewrite with no feature freeze.** The old app keeps growing, so the rewrite never finishes. Fix: use strangler fig, or move each area once and stop changes to it in the old app.
2. **Never finishing the strangler.** The last 10 percent is hard, so two apps run for years. Fix: set a date to remove the old app and track the routes left.
3. **Two apps writing the same table with different rules.** Data becomes inconsistent. Fix: one app owns each piece of data at a time.
4. **Two sets of migrations on one database.** EF6 and EF Core both change the schema and break each other. Fix: one owner for schema changes.
5. **No monitoring on the proxy.** Requests fail between the apps and nobody sees it. Fix: log at the front door and add Application Insights to both apps.

## Compare with

| | Big-bang rewrite | In-place upgrade | Side by side | Strangler fig |
| --- | --- | --- | --- | --- |
| How it works | Build new, switch once | Convert projects one by one | Two apps own different areas | Proxy routes each request to old or new |
| Value comes | At the end | At the end | Area by area | Route by route |
| Risk at switch | Very high | Medium | Low | Low |
| Extra cost | Two teams or a feature freeze | Low | Two apps to host | Two apps plus a proxy |
| Best for | Small apps | Small and medium apps with few blockers | Apps with clear separate areas | Large live apps |

## Where I used this

- Which strategy did your team use, or which would you suggest for your current app? Why?
- What was the front door: YARP, Azure Front Door, Application Gateway or IIS ARR?
- How did the old and new apps share login? What problems did you hit?
- What was the first feature you moved, and how did you prove it worked?

## Remember this

- Four strategies: rewrite, in-place upgrade, side by side, strangler fig.
- Strangler fig: a front door routes moved paths to the new app and the rest to the old app.
- In Microsoft's approach, the new ASP.NET Core app is the front door, with YARP as the fallback.
- Share auth (System.Web adapters or Entra ID) and give the database one schema owner.
- Rollback is a routing change. Keep old code until the new route is proven.
