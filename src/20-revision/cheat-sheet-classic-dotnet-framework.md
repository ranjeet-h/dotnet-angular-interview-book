# Cheat sheet: classic .NET Framework

> Type: Guide · Checked on: 2026-12-22

For .NET Framework 4.x work: MVC 5, Web API 2, WebForms, WCF and IIS.

## Versions

- 4.8.1 is the last version. New features go to modern .NET.
- 4.6.1 support ended on 26 April 2022. Plan a move to 4.6.2 or later, ideally 4.8.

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
