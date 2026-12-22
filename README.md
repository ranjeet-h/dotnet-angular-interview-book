# .NET and Angular Interview Book

An easy-English reference for .NET and Angular full stack interviews. It covers every version you may meet at work: .NET Framework 4.x (MVC 5, Web API 2, WebForms, WCF) through the newest .NET, and AngularJS through the newest Angular.

**Read it online:** https://ranjeet-h.github.io/dotnet-angular-interview-book/

## What is inside

| Part | Topic |
| --- | --- |
| 0 | Start here: how to use the book, reading paths, interview rounds |
| 1 | C# language |
| 2 | .NET runtime and platform |
| 3 | Classic .NET Framework 4.x |
| 4 | Moving to modern .NET |
| 5 | ASP.NET Core |
| 6 | Data: SQL Server, ADO.NET, EF6, EF Core |
| 7 | Angular and RxJS |
| 8 | Web basics, JavaScript and TypeScript |
| 9 | Full stack end to end |
| 10 | Testing and quality |
| 11 | Design principles, patterns and architecture |
| 12 | Cloud (Azure), Azure DevOps and deployment |
| 13 | Security |
| 14 | Performance and production troubleshooting |
| 15 | System design |
| 16 | Coding round in C# |
| 17 | Behavioural, managerial and HR rounds |
| 18 | Tech lead and architect rounds |
| 19 | Versions and what's new |
| 20 | Revision kit |

Every concept page has the same shape: why it exists, the idea in plain words, how it works, real code, version notes, interview questions with a 30-second answer, common mistakes, a comparison, and a short list to remember.

## Run it locally

```bash
mdbook serve --open
```

## Checks

```bash
python3 -m unittest discover -s tools/check   # tests for the checker
python3 tools/check/check_pages.py src         # structure and easy English on every page
mdbook build
```

## Growing the book

- Add questions from real interviews: see `docs/adding-a-page.md`.
- Update for a new .NET or Angular release: see `docs/release-checklist.md`.

> This is a study aid. Version facts carry a "Checked on" date. Always confirm details in the official docs for your version.
