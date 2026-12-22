# Building blocks: load balancers and CDN

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

One server can handle only so many requests. When it stops, the whole site stops. Users far from the server also wait longer for every file. A load balancer and a CDN solve these problems.

## The idea in plain words

Think of a bank with many counters and a token machine. The machine sends each person to a free counter. A closed counter gets no tokens. That is a **load balancer**: a part that spreads requests across several servers.

A CDN is like a local shop that stocks goods from a far factory. You walk to the shop, not to the factory. A **CDN** (content delivery network) is a set of servers in many places that keep copies of your files.

## How it works

```mermaid
flowchart LR
    U[User] --> E[CDN edge near the user]
    E -->|file not cached| O[Origin: your site]
    U --> LB[Load balancer]
    LB --> S1[API server 1]
    LB --> S2[API server 2]
```

1. The browser asks for a file. The nearest CDN server, called an **edge**, answers.
2. If the edge has no copy, it fetches the file from your server. Your server is the **origin**.
3. The edge keeps the copy for a set time, called the **TTL**.
4. API calls go to the load balancer.
5. The balancer picks a server using a rule.
6. A **health check** is a small request that asks a server "are you fine?". The balancer stops sending traffic to a server that fails it.

Common rules for picking a server:

- **Round robin:** each server in turn.
- **Least connections:** the server with the fewest open requests.
- **Weighted:** bigger servers get more requests.
- **Hash:** the same client or key goes to the same server.

**Layer 4** balancers look only at addresses and ports. **Layer 7** balancers read the HTTP request. So they can route by path or host name.

In Azure:

| Service | What it does |
|---|---|
| Load Balancer | Layer 4, inside one region |
| Application Gateway | Layer 7, one region, has a web firewall |
| Front Door | Global layer 7, with CDN caching and a firewall |
| Traffic Manager | Picks a region using DNS |

## Code you would write at work

Add a health endpoint that the balancer can call.

```csharp
// ASP.NET Core 6 and later
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddHealthChecks();

var app = builder.Build();
// The balancer calls this path and expects status 200.
app.MapHealthChecks("/health");
app.Run();
```

Set cache headers so the CDN and the browser know what to keep.

```csharp
app.UseStaticFiles(new StaticFileOptions
{
    OnPrepareResponse = ctx =>
    {
        // Angular build files have a hash in the name, so they never change.
        var isIndex = ctx.File.Name == "index.html";
        ctx.Context.Response.Headers["Cache-Control"] =
            isIndex ? "no-cache" : "public,max-age=31536000,immutable";
    }
});
```

`index.html` must be checked again on each visit. It points to the new hashed files after a release.

## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| .NET Framework 4.x on IIS | ARR or a hardware balancer; session often in memory | Move session out of the server |
| ASP.NET Core 2.2 and later | Built-in health checks | Give the balancer a health path |
| ASP.NET Core today | Kestrel behind a balancer or proxy | Read forwarded headers |

## Interview questions

### Q1. What does a load balancer do?

**Say this first:** It spreads requests across several servers. It also stops sending requests to a server that fails its health check. This gives more capacity and fewer outages.

<details>
<summary>Deeper answer</summary>

It also helps with releases. You can take one server out, update it, and put it back. Users do not notice. The balancer itself must not be a single point of failure, so cloud balancers run as many instances.

</details>

**Follow-ups:**
- Layer 4 or layer 7?
- What happens to users on a server that stops?

**Avoid saying:** "It makes the code faster." It adds capacity. One slow request stays slow.

### Q2. What is the difference between layer 4 and layer 7?

**Say this first:** Layer 4 routes by IP address and port. Layer 7 reads the HTTP request, so it can route by path, host or header.

<details>
<summary>Deeper answer</summary>

For example, layer 7 can send `/api/orders` to the orders service and `/images` to storage. It can also end TLS and run a web application firewall. Layer 4 does less work, so it is fast and works for any TCP or UDP traffic.

</details>

**Follow-ups:**
- Which Azure services match each layer?
- What is TLS offload?

**Avoid saying:** "Layer 7 is always better." It costs more work per request.

### Q3. What are sticky sessions, and why avoid them?

**Say this first:** Sticky sessions send one user to the same server every time. They are needed when the server keeps that user's state in memory. I prefer to keep state outside the server.

<details>
<summary>Deeper answer</summary>

With sticky sessions, load can become uneven. When a server stops, its users lose their session. Store session in Redis or SQL Server, or use a token that carries the user's identity. Azure App Service calls its sticky setting **ARR affinity**.

</details>

**Follow-ups:**
- What else must be shared between servers?
- How does SignalR behave behind a balancer?

**Avoid saying:** "Just turn on sticky sessions." It hides the real problem.

### Q4. Your app works on one server but fails on two. Why?

**Say this first:** Something is stored in one server's memory or disk. Session, in-memory cache, uploaded files and encryption keys are the usual causes.

<details>
<summary>Deeper answer</summary>

In classic ASP.NET, both servers need the same `machineKey`, or login cookies fail. In ASP.NET Core, share the data protection keys. Put uploaded files in Blob Storage. Use a distributed cache for data that must match.

</details>

**Follow-ups:**
- How would you share data protection keys in Azure?
- What about scheduled jobs running twice?

**Avoid saying:** "It is a network problem" before checking state.

### Q5. What is a CDN and when do you use it?

**Say this first:** A CDN keeps copies of files on servers close to users. I use it for Angular build files, images and downloads. It cuts load time and load on my server.

<details>
<summary>Deeper answer</summary>

It can cache some API responses too, but only public data that may be a little old. Never cache one user's private data for everyone.

</details>

**Follow-ups:**
- How do you release a new version?
- What is a cache purge?

**Avoid saying:** "CDN is for the database." It serves copies of responses, not queries.

### Q6. Users see the old Angular app after a release. What do you check?

**Say this first:** I check the cache headers on `index.html`. It should not be cached for long. The hashed JavaScript files can be cached for a year.

<details>
<summary>Deeper answer</summary>

Angular production builds add a hash to file names. A changed file gets a new name. The old `index.html` still points to old names. Set `no-cache` on it, or purge it from the CDN. Also check a service worker, which can serve old files.

</details>

**Follow-ups:**
- What if old chunks are deleted while users are active?
- How does a service worker update?

**Avoid saying:** "Ask users to clear their browser." Fix the headers.

## Mistakes in real projects

- **Session in server memory:** users get logged out. Fix: use a shared store or tokens.
- **Health check that always says OK:** a broken server still gets traffic. Fix: check what the app truly needs.
- **Health check that tests everything:** one slow database removes every server. Fix: keep the check light.
- **Losing the client IP:** logs show the balancer's address. Fix: use forwarded headers from trusted proxies only.
- **Caching private responses at the CDN:** one user sees another's data. Fix: send `no-store` for private data.

## Compare with

| Part | Main job |
|---|---|
| Load balancer | Spread requests across servers |
| Reverse proxy | Sit in front of servers and forward requests |
| API gateway | Add auth, limits and routing for APIs |
| CDN | Serve cached copies near users |

One product can do several of these jobs.

## Where I used this

- Which app of yours ran on more than one server?
- What state did you have to move out of the server?
- What cache headers did you set for your Angular files?
- What went wrong in a release, and how did you fix it?

## Remember this

- A balancer spreads load and skips unhealthy servers.
- Keep servers stateless.
- Layer 4 sees ports. Layer 7 sees HTTP.
- Cache hashed files long. Do not cache `index.html` long.
