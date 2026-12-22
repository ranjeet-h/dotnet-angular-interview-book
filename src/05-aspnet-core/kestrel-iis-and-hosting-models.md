# Kestrel, IIS and hosting models

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

You have run your .NET Framework apps on IIS for years. You publish, copy files, set up an app pool, and it works. Now the team moves one API to .NET 8. You copy the files to IIS and the browser shows "HTTP Error 500.19". Then, after a fix, it shows "500.30 - In-Process Start Failure".

ASP.NET Core does not run the way classic ASP.NET did. It has its own web server, called **Kestrel**. IIS can host it in two ways. In Azure and Linux, there is often a reverse proxy in front. You must know these pieces to deploy, debug and answer interview questions.

## The idea in plain words

Think of a large office building. The building has a reception desk at the gate. Visitors talk to reception first. Reception checks them and sends them to the right office.

- Your app's own staff is **Kestrel**, the web server inside your app.
- Reception at the gate is the **reverse proxy**: IIS, Nginx, or Azure's front end.
- **In-process** hosting is like your office sitting right at the reception desk. No walking is needed.
- **Out-of-process** hosting is like your office on another floor. Reception walks each visitor over.

**Kestrel** is the cross-platform web server built into ASP.NET Core. A **reverse proxy** is a server that receives requests from the internet and forwards them to your app. A **hosting model** says how IIS runs your ASP.NET Core app: inside the IIS worker process, or as a separate process.

## How it works

**Classic ASP.NET on .NET Framework**

1. IIS receives the request through HTTP.sys, the Windows kernel driver that listens on ports.
2. IIS hands it to the worker process, `w3wp.exe`, for your app pool.
3. Your app runs inside `w3wp.exe` through `System.Web`. In integrated pipeline mode, ASP.NET modules run as part of the IIS pipeline.
4. There is no separate web server. IIS is the host.

**ASP.NET Core on IIS**

1. You install the **.NET Hosting Bundle** on the server. It installs the .NET runtime and the **ASP.NET Core Module (ANCM)**. ANCM is the IIS module that starts and talks to your app.
2. The `web.config` tells ANCM how to start your app and which hosting model to use.
3. **In-process** (the default since ASP.NET Core 3.0): your app runs inside `w3wp.exe`. It uses the IIS HTTP Server, not Kestrel. There is no extra network hop, so it is faster.
4. **Out-of-process**: ANCM starts your app as a separate process, which runs Kestrel. IIS forwards each request to it over a local port, like a reverse proxy.
5. The app pool's ".NET CLR version" should be "No Managed Code". This is because the ASP.NET Core runtime, not the old CLR, runs your code.

```mermaid
flowchart LR
    U[Browser] --> H[HTTP.sys and IIS]
    H --> M[ASP.NET Core Module]
    M -->|In-process| W[w3wp.exe runs your app: IIS HTTP Server]
    M -->|Out-of-process| K[dotnet.exe runs your app: Kestrel]
```

**ASP.NET Core on Linux or containers**

1. Kestrel listens on a port, for example 8080.
2. A reverse proxy sits in front: Nginx, Apache, YARP, or the Azure platform's front end.
3. The proxy handles TLS (HTTPS), load balancing and sometimes static files. It then forwards the request to Kestrel.
4. Because the proxy forwards the request, your app sees the proxy's IP and maybe "http". The **forwarded headers middleware** reads `X-Forwarded-For` and `X-Forwarded-Proto` to restore the real client IP and scheme.

## Code you would write at work

The `web.config` that `dotnet publish` creates for IIS:

```xml
<!-- ASP.NET Core on IIS: ANCM starts the app in-process -->
<configuration>
  <system.webServer>
    <handlers>
      <add name="aspNetCore" path="*" verb="*" modules="AspNetCoreModuleV2" resourceType="Unspecified" />
    </handlers>
    <aspNetCore processPath="dotnet" arguments=".\OrdersApi.dll"
                hostingModel="inprocess"
                stdoutLogEnabled="false" stdoutLogFile=".\logs\stdout" />
  </system.webServer>
</configuration>
```

To debug a startup crash, set `stdoutLogEnabled="true"` for a short time. Make sure the `logs` folder exists. Turn it off after, because the file grows without limit.

Choose the hosting model in the project file:

```xml
<PropertyGroup>
  <!-- InProcess is the default since ASP.NET Core 3.0 -->
  <AspNetCoreHostingModel>OutOfProcess</AspNetCoreHostingModel>
</PropertyGroup>
```

Set Kestrel limits and ports in code (.NET 6 and later):

```csharp
builder.WebHost.ConfigureKestrel(options =>
{
    options.Limits.MaxRequestBodySize = 50 * 1024 * 1024; // allow 50 MB uploads; default is about 28.6 MB
    options.ListenAnyIP(8080);                           // listen on port 8080, all network cards
});
```

Restore the real client IP and scheme behind a proxy:

```csharp
builder.Services.Configure<ForwardedHeadersOptions>(options =>
{
    options.ForwardedHeaders = ForwardedHeaders.XForwardedFor | ForwardedHeaders.XForwardedProto;
    // By default only localhost proxies are trusted. Add your proxy or network here.
    options.KnownProxies.Add(IPAddress.Parse("10.0.0.4"));
});

var app = builder.Build();
app.UseForwardedHeaders(); // run first, so later middleware sees the real IP and https
app.UseHttpsRedirection();
```

When hosted in IIS in-process, the IIS server's options control some limits:

```csharp
builder.Services.Configure<IISServerOptions>(options =>
{
    options.MaxRequestBodySize = 50 * 1024 * 1024; // also raise maxAllowedContentLength in web.config
});
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x: ASP.NET, MVC 5, WebForms | Runs only inside IIS (or IIS Express) through `System.Web`. App pool has a CLR version (v4.0) and a pipeline mode (Integrated or Classic). Web API 2 and SignalR 2 can also self-host with OWIN (`Microsoft.Owin.Hosting`). | "Our .NET Framework app runs in IIS in w3wp.exe. There is no Kestrel." |
| ASP.NET Core 1.x to 2.1 | Kestrel plus IIS as a reverse proxy only (out-of-process). In 1.x, Microsoft said not to put Kestrel on the internet without a proxy. From 2.0, Kestrel can face the internet. | "Early Core always ran out-of-process behind IIS." |
| ASP.NET Core 2.2 | In-process hosting added with ANCM V2. | "2.2 added in-process hosting for better speed." |
| ASP.NET Core 3.0 to 5 | In-process became the default for new projects. | "In-process is the default since 3.0." |
| .NET 6 to 7 | Minimal hosting: `builder.WebHost.ConfigureKestrel`. HTTP/3 support in Kestrel (preview in 6, supported in 7, needs OS support). | "Config moved to Program.cs." |
| .NET 8 to 10 and later | Container images listen on port 8080 by default and include a non-root user. `ASPNETCORE_HTTP_PORTS` sets ports. Same IIS hosting models. | "In .NET 8 containers, the default port is 8080, not 80." |
| Azure App Service | Windows plans run your app on IIS with ANCM. Linux plans run Kestrel in a container behind the platform's front end. | "On App Service Windows it is IIS in-process; on Linux it is Kestrel behind a proxy." |

## Interview questions

### Q1. What is Kestrel?

**Say this first:** Kestrel is the cross-platform web server built into ASP.NET Core. It runs inside your app's process and listens for HTTP requests. It is fast and works on Windows, Linux and macOS.

<details>
<summary>Deeper answer</summary>

Every ASP.NET Core app has a server. By default it is Kestrel. On Windows you can also use HTTP.sys (`UseHttpSys`), and inside IIS in-process the IIS HTTP Server is used. Kestrel supports HTTP/1.1, HTTP/2, HTTPS and, on supported systems, HTTP/3.

Kestrel can face the internet on its own. Many teams still put a reverse proxy in front for TLS, load balancing, many apps on one port, and Windows authentication.

</details>

**Follow-ups:**
- Can Kestrel be used without IIS or Nginx?
- How do you set the port Kestrel listens on?

**Avoid saying:** "Kestrel is only for development." It is a production web server.

### Q2. What is the difference between in-process and out-of-process hosting in IIS?

**Say this first:** In-process runs the app inside the IIS worker process, `w3wp.exe`, using the IIS HTTP Server. Out-of-process runs the app as its own process with Kestrel, and IIS forwards requests to it. In-process is faster because there is no extra hop. It is the default since ASP.NET Core 3.0.

<details>
<summary>Deeper answer</summary>

| | In-process | Out-of-process |
| --- | --- | --- |
| Process | `w3wp.exe` | `dotnet.exe` or your app's .exe |
| Server | IIS HTTP Server | Kestrel |
| Speed | Faster | One extra local hop |
| Apps per app pool | One | Many, but one app per pool is still advised |
| Startup error | 500.30 | 502.5 |

Choose out-of-process when you need Kestrel-only features, or when you want the app to restart without IIS. You also need it to run more than one Core app in one app pool.

</details>

**Follow-ups:**
- Where do you set the hosting model?
- Which one did your project use?

**Avoid saying:** "In-process means Kestrel runs inside IIS." In-process uses the IIS HTTP Server, not Kestrel.

### Q3. What is the ASP.NET Core Module?

**Say this first:** ANCM is an IIS native module that connects IIS to ASP.NET Core. It starts the app, restarts it if it crashes, and passes requests to it, either in-process or out-of-process. You get it by installing the .NET Hosting Bundle.

<details>
<summary>Deeper answer</summary>

ANCM reads the `<aspNetCore>` element in `web.config`. It also watches for a file named `app_offline.htm` in the app folder. When that file is present, ANCM stops the app and shows the file. Web Deploy uses this to release locked DLLs during deployment.

If the Hosting Bundle is missing, IIS does not know the `aspNetCore` element. It shows "500.19, configuration data is invalid". If you install IIS after the bundle, you must repair the bundle.

</details>

**Follow-ups:**
- What does app_offline.htm do?
- What does 500.30 mean and how do you debug it?

**Avoid saying:** "ANCM is the same as the old ASP.NET ISAPI module." ANCM is a new module only for ASP.NET Core.

### Q4. Why put a reverse proxy in front of Kestrel?

**Say this first:** A reverse proxy handles work that should sit at the edge. Examples are TLS certificates, load balancing across instances, and hosting many apps on port 443. It also adds request filtering. Kestrel then only runs the app.

<details>
<summary>Deeper answer</summary>

In Azure, the proxy is often given to you. App Service, Azure Front Door, Application Gateway and Azure Container Apps ingress all forward to your app. In Kubernetes, an ingress controller like Nginx does it. YARP is Microsoft's reverse proxy library for .NET, which you can use to build your own gateway.

The catch is that the app sees the proxy, not the user. So enable the forwarded headers middleware. Otherwise `RemoteIpAddress` is wrong, HTTPS redirect loops can happen, and generated links use `http`.

</details>

**Follow-ups:**
- What does the forwarded headers middleware do?
- What is YARP?

**Avoid saying:** "Kestrel is not secure, so it needs a proxy." Kestrel is safe to expose since 2.0; the proxy is for edge features.

### Q5. Your ASP.NET Core app on IIS shows 500.30 or 502.5. How do you debug it?

**Say this first:** Both mean the app failed to start. 500.30 is for in-process and 502.5 is for out-of-process. I check the Windows Event Log, then turn on stdout logging in `web.config`. I also run the app from the command line with `dotnet OrdersApi.dll` to see the error.

<details>
<summary>Deeper answer</summary>

Common causes:

- The right .NET runtime or Hosting Bundle is not installed.
- A bad `appsettings.json` or a missing connection string makes startup throw.
- The app pool identity cannot read the folder or a certificate.
- The app targets x64 but the app pool has "Enable 32-bit applications" set to true.

Running `dotnet OrdersApi.dll` in the site folder often shows the real exception at once. Remember to turn stdout logging off again.

</details>

**Follow-ups:**
- What does 500.19 mean?
- How do you see startup errors in Azure App Service? (Log stream and Kudu)

**Avoid saying:** "We restart IIS until it works." Restarting hides the cause.

### Q6. How does hosting differ between Azure App Service on Windows and on Linux?

**Say this first:** On Windows plans, App Service runs your app on IIS with ANCM, usually in-process. On Linux plans, your app runs Kestrel inside a container, and the platform's front end forwards requests to it. In both cases Azure terminates TLS at the front end.

<details>
<summary>Deeper answer</summary>

On Linux, the app must listen on the port the platform expects. Azure sets this through environment variables. Because TLS ends at the front end, the app sees plain HTTP. Set the app setting `ASPNETCORE_FORWARDEDHEADERS_ENABLED` to `true` so ASP.NET Core reads the forwarded headers. In Azure DevOps pipelines, you deploy to both the same way, with the Azure Web App task and a zip package or a container image.

</details>

**Follow-ups:**
- Why might `Request.Scheme` say "http" on App Service Linux?
- What is a deployment slot, and how does it relate to hosting?

**Avoid saying:** "Linux App Service uses IIS too." Linux plans do not use IIS.

### Q7. How is hosting ASP.NET Core different from hosting classic ASP.NET?

**Say this first:** Classic ASP.NET runs only inside IIS, through `System.Web`, and IIS is the host. ASP.NET Core is a console app with its own server. It can run anywhere: IIS, a Windows service, Linux, or a container.

<details>
<summary>Deeper answer</summary>

In classic ASP.NET, the app pool loads the .NET Framework CLR (v4.0). `Global.asax` events like `Application_Start` mark the app's start. In ASP.NET Core, `Program.Main` builds a host and calls `Run`. The app pool is set to "No Managed Code", because IIS only forwards to ANCM.

Classic apps can use Windows authentication and IIS modules directly. In Core, Windows authentication works through IIS or HTTP.sys, or with the Negotiate package on Kestrel.

</details>

**Follow-ups:**
- What does "No Managed Code" mean for an app pool?
- How do you run ASP.NET Core as a Windows service?

**Avoid saying:** "Core cannot run on IIS." It runs on IIS through ANCM.

## Mistakes in real projects

1. **Hosting Bundle not installed, or installed before IIS.** IIS shows 500.19. Fix: install or repair the Hosting Bundle, then restart IIS.
2. **Forwarded headers missing behind a proxy.** Logs show the proxy IP, and HTTPS redirects loop. Fix: `UseForwardedHeaders` first, with known proxies set.
3. **Leaving stdout logging on.** The log file fills the disk. Fix: use it only to debug startup, then use Serilog or Application Insights.
4. **Upload size limits in two places.** Kestrel or IIS server options allow 50 MB, but IIS request filtering still blocks at about 28.6 MB. Fix: raise `maxAllowedContentLength` in `web.config` too.
5. **Hard-coding port 80 in a .NET 8 container.** The image listens on 8080 by default, so the health probe fails. Fix: use port 8080, or set `ASPNETCORE_HTTP_PORTS`.

## Compare with

| | Kestrel | IIS | HTTP.sys |
| --- | --- | --- | --- |
| What it is | Web server inside your app | Full Windows web server and process manager | Windows kernel driver, usable as a server for ASP.NET Core |
| Platforms | Windows, Linux, macOS | Windows only | Windows only |
| Runs classic ASP.NET | No | Yes | No |
| Windows authentication | With the Negotiate package | Built in | Built in |
| Typical use | Containers, Linux, behind a proxy | Windows servers, App Service Windows | Windows apps that need kernel features without IIS |

## Where I used this

- Where does your current .NET Framework app run: on-premises IIS, an Azure VM, or App Service?
- Have you set up an app pool? What identity and pipeline mode did it use?
- Did you ever debug a startup error like 500.19, 500.30 or 502.5? What was the cause?
- If your team moved to .NET 8, would you deploy to App Service Windows, Linux, or containers? Why?

## Remember this

- Kestrel is ASP.NET Core's built-in, cross-platform web server.
- IIS hosts Core through ANCM, from the .NET Hosting Bundle.
- In-process (default since 3.0) runs in `w3wp.exe` with the IIS HTTP Server. Out-of-process runs Kestrel behind IIS.
- Behind any proxy, use the forwarded headers middleware.
- 500.30 means in-process start failure; 502.5 means out-of-process failure; 500.19 often means the Hosting Bundle is missing.
</content>
</invoke>
<invoke name="Bash">
<parameter name="command">cd /mnt/project-files/dotnet-angular-interview-book; python3 tools/check/check_pages.py src/05-aspnet-core/kestrel-iis-and-hosting-models.md