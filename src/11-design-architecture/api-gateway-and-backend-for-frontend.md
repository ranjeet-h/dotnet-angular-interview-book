# API gateway and backend for frontend

> Type: A · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

An Angular app must talk to six microservices. It needs six addresses, six CORS set-ups and six places to check the login. The home page makes nine calls. On a slow mobile network it takes eight seconds.

Then the mobile team joins. They want small answers. The web team wants full details. Both ask the same API to change in different ways.

An API gateway gives one front door. A backend for frontend gives each app its own helper behind that door.

## The idea in plain words

An **API gateway** is like the main gate of a big housing society. There is one address for visitors. The guard checks the pass, writes in the register and says, "Tower C, second lift." The guard does not cook or clean. The guard only checks and directs.

A **backend for frontend** is like a personal assistant for each family. The assistant knows what this family likes. They collect the milk, the newspaper and the parcel in one trip.

- **API gateway:** one entry point that sends each request to the right service, and does shared checks on the way.
- **Backend for frontend (BFF):** a small backend made for one type of client, such as web or mobile.

A gateway belongs to everyone. A BFF belongs to one frontend team.

## How it works

A request through the gateway:

1. The browser calls one address, like `https://api.shop.in/orders/5`.
2. The gateway ends the TLS connection. It checks the token and the rate limit.
3. It looks at the path and finds the matching **route**.
4. It sends the request to the right service. It may add a header, such as a correlation id.
5. The answer goes back the same way. The gateway may cache it.

With a BFF, there is one more job. The BFF calls two or three services, joins the results and returns only what the screen needs. This is called **aggregation**.

```mermaid
flowchart LR
    W[Angular web app] --> WB[Web BFF]
    M[Mobile app] --> MB[Mobile BFF]
    WB --> G[API gateway]
    MB --> G
    G --> O[Orders]
    G --> C[Catalogue]
    G --> P[Payments]
    X[Partner company] --> G
```

This picture is one option. Some teams put the BFF behind the gateway. Small systems use only one of the two.

A BFF also makes the login safer. The browser keeps only a cookie that JavaScript cannot read. The access token stays on the server side.

## Code you would write at work

A gateway with **YARP** (Yet Another Reverse Proxy), a library from Microsoft for ASP.NET Core. A **reverse proxy** takes requests from clients and passes them to servers behind it.

```csharp
// Program.cs, .NET 8 and later, package Yarp.ReverseProxy
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddReverseProxy()
    .LoadFromConfig(builder.Configuration.GetSection("ReverseProxy"));
builder.Services.AddAuthentication("Bearer").AddJwtBearer();   // settings come from configuration
builder.Services.AddAuthorization(o =>
    o.AddPolicy("signed-in", p => p.RequireAuthenticatedUser()));
builder.Services.AddRateLimiter(o =>
{
    o.RejectionStatusCode = StatusCodes.Status429TooManyRequests; // the default is 503
    o.AddFixedWindowLimiter("standard", w =>
    {
        w.PermitLimit = 100;
        w.Window = TimeSpan.FromMinutes(1);
    });
});

var app = builder.Build();
app.UseAuthentication();
app.UseAuthorization();
app.UseRateLimiter();
app.MapReverseProxy();
app.Run();
```

```json
{
  "ReverseProxy": {
    "Routes": {
      "orders": {
        "ClusterId": "orders",
        "AuthorizationPolicy": "signed-in",
        "RateLimiterPolicy": "standard",
        "Match": { "Path": "/orders/{**rest}" }
      }
    },
    "Clusters": {
      "orders": {
        "Destinations": {
          "one": { "Address": "https://orders-api.internal/" }
        }
      }
    }
  }
}
```

This limiter is shared by all users of the route. For a limit per user, add a policy that splits the count by user id.

A BFF endpoint that joins three services for one screen:

```csharp
// Web BFF: one call from Angular in place of three
app.MapGet("/bff/home", async (OrdersClient orders, CatalogueClient catalogue,
    OffersClient offers, ILogger<Program> logger, CancellationToken ct) =>
{
    var ordersTask = orders.GetRecentAsync(ct);       // start all three together
    var productsTask = catalogue.GetTopAsync(ct);
    var offersTask = GetOffersOrEmptyAsync();

    await Task.WhenAll(ordersTask, productsTask, offersTask);
    return Results.Ok(new
    {
        Orders = await ordersTask,
        Products = await productsTask,
        Offers = await offersTask
    });

    async Task<List<OfferDto>> GetOffersOrEmptyAsync()
    {
        try { return await offers.GetTodayAsync(ct); }
        catch (HttpRequestException ex)
        {
            logger.LogWarning(ex, "Offers are down");
            return new List<OfferDto>();              // offers are optional, so the page still loads
        }
    }
}).RequireAuthorization();
```

A policy in Azure API Management (APIM), the ready-made gateway from Azure. No C# is needed:

```xml
<policies>
  <inbound>
    <base />
    <!-- Reject the call here if the token is not valid -->
    <validate-jwt header-name="Authorization" failed-validation-httpcode="401">
      <openid-config url="https://login.microsoftonline.com/{tenant-id}/v2.0/.well-known/openid-configuration" />
      <audiences><audience>api://shop-api</audience></audiences>
    </validate-jwt>
    <!-- 100 calls in 60 seconds for each caller address -->
    <rate-limit-by-key calls="100" renewal-period="60"
        counter-key="@(context.Request.IpAddress)" />
  </inbound>
  <backend><base /></backend>
  <outbound><base /></outbound>
  <on-error><base /></on-error>
</policies>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x on IIS | IIS with URL Rewrite and Application Request Routing (ARR) works as a reverse proxy. Shared checks use an `HttpModule` or a `DelegatingHandler`. | "We used IIS ARR as the front door." |
| .NET Core 2.x and later | **Ocelot**, a community gateway set up with a JSON file. | "Ocelot was common in older microservice projects." |
| Modern .NET | **YARP** from Microsoft. It uses the normal ASP.NET Core pipeline, so your middleware works in it. | "For a gateway in code I choose YARP." |
| .NET 7 and later | Built-in rate limiting middleware. YARP routes can name a rate limit policy (.NET 7 and later). | "Rate limits do not need an extra package now." |
| Any version, on Azure | **Azure API Management** works in front of any HTTP API, old or new. | "APIM can sit in front of our 4.6.1 API today." |

## Interview questions

### Q1. What is an API gateway, and what does it do?

**Say this first:** It is one entry point in front of many services. It sends each request to the right service. It also does shared work, such as checking tokens, rate limits, logging and TLS. Clients need to know only one address.

<details>
<summary>Deeper answer</summary>

Jobs of a gateway:

- **Routing:** `/orders` goes to the Orders service.
- **Security:** checks the token and blocks bad callers.
- **Rate limiting:** stops one client from using everything.
- **TLS:** the outside certificate lives in one place.
- **Caching:** keeps answers that rarely change.
- **Monitoring:** adds a correlation id and logs each call.
- **Versioning:** sends `/v1` and `/v2` to different services.

The gateway must not hold business rules. If a price rule sits there, two teams must change it and nobody owns it.

</details>

**Follow-ups:**
- Which gateway did you use?
- What should you not put in a gateway?

**Avoid saying:** "It is the same as a load balancer." A load balancer spreads traffic over copies of the same app. A gateway picks between different apps and checks the request.

### Q2. What is the backend for frontend pattern?

**Say this first:** Each type of client gets its own small backend. The web BFF returns full details for a big screen. The mobile BFF returns less data. Each frontend team can change its BFF without asking others.

<details>
<summary>Deeper answer</summary>

What a BFF does well:

- Joins many calls into one, close to the services, where the network is fast.
- Shapes the data for the screen, so Angular has less mapping code.
- Keeps tokens away from the browser.
- Hides changes in the services from the app in the store. Users do not update mobile apps at once.

What it costs: one more app to deploy, watch and secure. Two BFFs can also hold the same code twice. That is fine for screen logic. It is not fine for business rules.

</details>

**Follow-ups:**
- Do iOS and Android need separate BFFs? (Often one is enough, if the screens are alike.)
- How is it different from GraphQL? (With GraphQL, the client picks the fields from one shared endpoint.)

**Avoid saying:** "The BFF holds the business logic for the frontend." Business rules stay in the services.

### Q3. What is the difference between an API gateway and a BFF?

**Say this first:** A gateway is shared by all clients and does general work like routing and security. A BFF is made for one client and shapes the data for its screens. You can use both together.

<details>
<summary>Deeper answer</summary>

| | API gateway | BFF |
| --- | --- | --- |
| Serves | All clients | One client type |
| Owned by | Platform team | Frontend team |
| Work | Routing, tokens, limits | Joining and shaping data, login cookie |
| Contains code | Mostly configuration | Real C# code |
| Changes | Rarely | With each new screen |
| Example | Azure API Management | An ASP.NET Core app with YARP |

A small product with one Angular app and one API needs neither.

</details>

**Follow-ups:**
- When would you need both?
- Where does the BFF sit, before or after the gateway?

**Avoid saying:** "A BFF is a gateway with another name." The owner and the purpose are different.

### Q4. How does a BFF make an Angular login safer?

**Say this first:** Without a BFF, the access token sits in the browser, and a script attack can steal it. With a BFF, the server does the login and keeps the token. The browser gets only an `HttpOnly` cookie, which JavaScript cannot read.

<details>
<summary>Deeper answer</summary>

The flow:

1. Angular sends the user to `/bff/login`.
2. The BFF does the OpenID Connect login with Microsoft Entra ID, using the code flow.
3. The BFF keeps the tokens on the server side and sends a cookie. The cookie is `HttpOnly`, `Secure` and `SameSite`.
4. Angular calls `/bff/...` on the same site. The browser adds the cookie.
5. The BFF adds the access token and calls the real API.

Cookies bring back one risk: **CSRF**. That is when another site makes the browser send a request with your cookie. So use `SameSite`, plus an antiforgery token or a required custom header.

If a script attack happens, the attacker can still send calls while the page is open. But they cannot take the token away and use it later.

</details>

**Follow-ups:**
- Where does ASP.NET Core store the token when `SaveTokens` is true? (Inside the encrypted cookie by default. A server-side ticket store is another option.)
- Do you still need CORS? (Not if Angular and the BFF share one origin.)

**Avoid saying:** "With a BFF, XSS is no longer a problem." It limits the damage. You must still prevent XSS.

### Q5. If the gateway checks the token, do the services need to check it too?

**Say this first:** Yes. The gateway stops bad calls early, but a service must not trust the network. Each service checks the token and the user's rights again. Only the service knows if this user may see this order.

<details>
<summary>Deeper answer</summary>

This is called **defence in depth**, or zero trust. If someone reaches the internal network, or a wrong route opens a service, the service is still safe.

Split the work like this:

- **Gateway:** is the token valid, and is it for our system?
- **Service:** does this user have the role, and do they own this record?

If the gateway only passes a header such as `X-User-Id`, anyone inside the network can fake it. Pass the token, not a plain header. Also close the network: private endpoints in Azure, so that only the gateway can reach the services.

</details>

**Follow-ups:**
- Does checking twice cost much time? (No. A JWT check is a quick signature check in memory.)
- How do services call each other safely? (Managed identity or client credentials.)

**Avoid saying:** "The services are internal, so they need no login."

### Q6. What are the drawbacks of an API gateway?

**Say this first:** It can be a single point of failure. It adds a small delay to each call. It can also become a place where every team waits. I run several copies, keep it free of business logic and let teams own their routes.

<details>
<summary>Deeper answer</summary>

How to reduce each risk:

- **Failure:** at least two instances, health checks and more than one availability zone.
- **Delay:** keep the gateway in the same region, and reuse connections.
- **Team waiting:** keep the routes in Git, and deploy them with an Azure DevOps pipeline. Each team changes its own file.
- **Timeouts:** the gateway needs a timeout for each service. Without it, one slow service uses up all connections.

Aggregation has its own risk. If you call five services and need all five, any one of them can break the page. Decide which parts are optional and return the rest.

</details>

**Follow-ups:**
- What happens when one of the joined calls fails?
- Should the gateway retry? (Only safe calls like GET. And do not retry at every layer, or one failure becomes many calls.)

**Avoid saying:** "There are no drawbacks, because Azure manages it." You still own the routes, limits and cost.

### Q7. Azure API Management, YARP, Application Gateway or Front Door: which one would you use?

**Say this first:** API Management when I publish APIs to other teams or partners and need keys, limits and docs. YARP when I want a gateway in C#, or a BFF. Application Gateway and Front Door route web traffic and have a web firewall, but they do not manage APIs.

<details>
<summary>Deeper answer</summary>

| Option | What it is | Choose it when |
| --- | --- | --- |
| Azure API Management | Full API gateway with a developer portal and policies | Partners use your APIs, or many teams share rules |
| YARP | A reverse proxy library in your ASP.NET Core app | You want code control, a BFF or a slow migration |
| Application Gateway | Regional HTTP load balancer with a web firewall | Traffic enters one Azure region |
| Azure Front Door | Global entry point with caching and a web firewall | Users are in many countries |

They can work together: Front Door, then API Management, then the services. Each one adds cost, so start with one.

</details>

**Follow-ups:**
- What is a WAF? (Web application firewall. It blocks known attacks, like SQL injection patterns.)
- How would you use YARP to move from .NET Framework to modern .NET?

**Avoid saying:** "API Management for every project." For one internal API it can cost more than the API itself.

### Q8. How can a gateway help you move an old .NET Framework app?

**Say this first:** I put YARP in front of the old app. At first, all traffic goes to it. Then I build one feature in the new app and change only that route. Users see one address and notice nothing.

<details>
<summary>Deeper answer</summary>

This is the [strangler fig pattern](../04-moving-to-modern-dotnet/migration-strategies-rewrite-side-by-side-strangler-fig.md):

1. The new ASP.NET Core app has YARP inside. Its last route sends everything to the old app.
2. You move `/products` to the new app. Its own controllers answer first.
3. All other paths still reach the old MVC 5 or WebForms app.
4. You repeat until the old app has no traffic. Then you switch it off.

If a new page has a problem, you change the route back in minutes. The hard part is the shared login and session between the two apps.

</details>

**Follow-ups:**
- How do both apps share the login cookie?
- How do you send only 10% of users to the new page? (Weights or rules in YARP code, Front Door or App Service slots.)

**Avoid saying:** "We need a gateway only for microservices." It is just as useful for migration.

## Mistakes in real projects

1. **Business rules in the gateway.** A discount rule sits in an APIM policy, and nobody tests it. Fix: move it to a service.
2. **One BFF for all clients.** It becomes the same shared API again, with `if (isMobile)` everywhere. Fix: one BFF for each client type.
3. **Services open to the internet behind the gateway.** Attackers call them directly and skip the limits. Fix: use private endpoints or access restrictions.
4. **Calls one after another in the BFF.** Three calls of 300 ms take 900 ms. Fix: start them together and use `Task.WhenAll`.
5. **Wrong client IP.** The service sees the gateway's IP for all users, so the per-IP limit blocks everyone. Fix: use forwarded headers, and trust only your own proxy.

## Compare with

| | API gateway | BFF | Load balancer | Reverse proxy |
| --- | --- | --- | --- | --- |
| Main job | One door to many APIs | Shape data for one client | Spread load over copies | Pass requests to servers behind |
| Knows about users and tokens | Yes | Yes | No | Not by itself |
| Joins data | Sometimes | Yes | No | No |
| Azure or .NET example | API Management | ASP.NET Core with YARP | Azure Load Balancer | YARP, IIS ARR |

## Where I used this

- How does your Angular app reach the API today? One address or many?
- Which page makes the most API calls? Could one BFF call replace them?
- Where does your app keep the access token? Would you change that now?
- Is there an APIM, IIS ARR or F5 in front of your app? What does it check?

## Remember this

- Gateway: one door for all clients. BFF: one helper for one client.
- Gateway does routing, tokens and limits. It never holds business rules.
- BFF joins calls and keeps tokens out of the browser.
- Services must still check the token and the user's rights.
- YARP for code and migration. API Management for publishing APIs.
