# Cheat sheet: classic .NET Framework

> Type: Guide · Checked on: 2026-12-22

For .NET Framework 4.x work: MVC 5, Web API 2, WebForms, WCF and IIS.

## Versions

- 4.8.1 is the last version. New features go to modern .NET.
- 4.6.1 support ended on 26 April 2022.
- 4.6.2 support ends on 12 January 2027. Move to 4.8.

## MVC 5 request flow

1. IIS passes the request into the integrated pipeline.
2. The routing module matches a route.
3. The controller factory creates the controller.
4. Authentication and authorization filters run.
5. Model binding and validation run.
6. Action filters run, then the action.
7. Result filters run, then the view renders.

Details: [MVC 5 request lifecycle](../03-classic-dotnet-framework/mvc5-request-lifecycle.md).

## Filter order in MVC 5

Authentication, authorization, action, result. Exception filters run when something throws.

## Passing data to a view

| Tool | Lives for |
| --- | --- |
| `ViewData` | This request |
| `ViewBag` | This request (dynamic wrapper over `ViewData`) |
| `TempData` | Until read, often across one redirect |
| View model | This request, with compile-time types |

## Web API 2

- Controllers inherit from `ApiController`.
- `IHttpActionResult` is easier to test than `HttpResponseMessage`.
- A `DelegatingHandler` sees every request before the controller.
- Content negotiation picks JSON or XML from the `Accept` header.

## WebForms page events

PreInit, Init, Load, control events, PreRender, Render, Unload.

- ViewState is restored between Init and Load.
- Check `IsPostBack` before you fill controls.
- `Server.Transfer` stays on the server. `Response.Redirect` asks the browser to make a new request.

## State

| Place | Stored | Scope |
| --- | --- | --- |
| ViewState | In the page | One page |
| Session | Server (InProc by default) | One user |
| Application | Server | All users |
| Cache | Server, can expire | All users |
| Cookie | Browser | One browser |

InProc session is lost when the app pool recycles. Use StateServer or SQL Server for web farms.

## WCF

- An endpoint is **A**ddress, **B**inding, **C**ontract.

| Binding | Use |
| --- | --- |
| `basicHttpBinding` | Old SOAP clients |
| `wsHttpBinding` | SOAP with WS standards |
| `netTcpBinding` | Fast calls between .NET apps |
| `netNamedPipeBinding` | Same machine |

Instance modes: `PerCall`, `PerSession`, `Single`. Concurrency: `Single`, `Reentrant`, `Multiple`.

## IIS and config

- An app pool is a separate worker process for one or more apps.
- `HttpModule` sees many requests. `HttpHandler` answers one kind of request.
- `Global.asax` has `Application_Start` and `Application_Error`.
- Config transforms change `web.config` for each environment.
- Do not block on async code with `.Result`. It can deadlock the request.

## MVC 5 quick code

```csharp
[HttpPost]
[ValidateAntiForgeryToken]           // pairs with @Html.AntiForgeryToken()
public ActionResult Edit(ClaimModel model)
{
    if (!ModelState.IsValid) return View(model);
    // save
    return RedirectToAction("Index"); // Post, Redirect, Get
}
```

## Action result types

| Result | Gives |
| --- | --- |
| `ViewResult` | A full page |
| `PartialViewResult` | A piece of a page |
| `JsonResult` | JSON. GET is blocked unless you allow it. |
| `RedirectToRouteResult` | A redirect |
| `FileResult` | A download |

## Authentication

| Kind | How |
| --- | --- |
| Forms | Login page and a cookie |
| Windows | Domain account, common on intranets |
| OWIN / Identity | Cookie or external login middleware |

`[Authorize]` protects actions. `[AllowAnonymous]` opens one action.

## Async on .NET Framework

- Mixing `.Result` with `await` can deadlock, due to the request context.
- `ConfigureAwait(false)` in library code avoids needing the context.
- After it, do not expect `HttpContext.Current`. Read what you need first.
- A session that allows writes can make one user's requests wait in line.

## Errors and logging

- `customErrors` and `httpErrors` in `web.config` control error pages.
- `HandleErrorAttribute` handles errors from MVC actions.
- Web API 2 uses exception filters and `IExceptionHandler`.
- Use log4net, NLog or Serilog. Log the request id.

## Upgrade notes

- WebForms, WCF server code and `System.Web` do not move as they are.
- Class libraries can often target .NET Standard 2.0.
- .NET Standard 2.0 works with 4.6.1, but 4.7.2 or later is much smoother.
- Move one slice at a time. A proxy can route between old and new apps.

## Lines they want to hear

- "IIS hosts it, and the app pool isolates it."
- "ViewState is page data, not security."
- "I keep InProc session small, or move it off the server."

## Ten-second answers

| Question | Answer |
| --- | --- |
| `Response.Redirect` or `Server.Transfer`? | Redirect uses a new request. Transfer stays on the server. |
| `HttpHandler` or `HttpModule`? | Handler makes the response. Module runs around many requests. |
| Partial view or view component? | View components are ASP.NET Core. MVC 5 uses partials and child actions. |
| What is bundling? | It joins and shrinks CSS and script files. |
| `Web.config` or `Global.asax`? | Config holds settings. `Global.asax` holds app events. |
| What is an app pool recycle? | The worker process restarts, and memory is cleared. |
| What is GAC? | A shared store for strong-named assemblies. |
| SOAP or REST? | SOAP has a strict contract and envelope. REST uses HTTP verbs. |
| Where does `OutputCache` apply? | On an action or controller, to cache the response. |
| Is Web API 2 the same as MVC 5? | No. Separate pipelines and base classes. |
