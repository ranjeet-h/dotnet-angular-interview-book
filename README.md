<div align="center">

# .NET and Angular Interview Book

An easy-English reference for .NET and Angular full stack interviews, from C# basics to system design and lead rounds.

[![Deploy GitHub Pages](https://github.com/ranjeet-h/dotnet-angular-interview-book/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/ranjeet-h/dotnet-angular-interview-book/actions/workflows/deploy-pages.yml)

### [Read the book online](https://ranjeet-h.github.io/dotnet-angular-interview-book/)

</div>

![A page of the book: sidebar with the parts on the left, the dependency injection page on the right](docs/images/book-page.png)

## At a glance

| | |
| --- | --- |
| Pages | 415 in 21 parts, plus a welcome page |
| Interview questions | 2,783 |
| .NET coverage | .NET Framework 4.x to the newest .NET |
| Angular coverage | AngularJS to the newest Angular |
| Cloud examples | Azure and Azure DevOps |
| Database examples | SQL Server (T-SQL) |

## Who it is for

- Full stack developers who work with .NET and Angular.
- .NET backend developers and Angular developers.
- Freshers who need the basics and the coding round.
- Senior developers and tech leads preparing for design and leadership rounds.
- Teams on classic .NET Framework that are moving to modern .NET.

The writing is in easy English, with examples from everyday life and interview rounds as they are commonly run in India.

## What is covered

| Part | Topic | Pages |
| --- | --- | --- |
| 0 | Start here: how to use the book, reading paths, interview rounds, glossary | 6 |
| 1 | C# language, including output questions | 50 |
| 2 | .NET runtime and platform | 9 |
| 3 | Classic .NET Framework 4.x: MVC 5, Web API 2, WebForms, WCF, IIS | 36 |
| 4 | Moving to modern .NET | 11 |
| 5 | ASP.NET Core, including a CRUD coding round | 30 |
| 6 | Data: SQL Server, ADO.NET, EF6, EF Core, Redis, NoSQL | 40 |
| 7 | Angular and RxJS, including AngularJS and machine coding | 45 |
| 8 | Web basics, JavaScript and TypeScript | 16 |
| 9 | Full stack end to end | 10 |
| 10 | Testing and quality | 10 |
| 11 | Design principles, patterns and architecture | 18 |
| 12 | Cloud, DevOps and deployment | 16 |
| 13 | Security | 10 |
| 14 | Performance and production troubleshooting | 10 |
| 15 | System design and low-level design | 18 |
| 16 | Coding round in C# | 12 |
| 17 | Behavioural, managerial and HR rounds | 14 |
| 18 | Tech lead and architect rounds | 10 |
| 19 | Versions and what's new | 30 |
| 20 | Revision kit: cheat sheets, mock interviews, question index | 14 |

Most topic pages follow the same shape: why it exists, the idea in plain words, how it works, code, version notes, interview questions with a short answer and a deeper one, common mistakes, a comparison and a short list to remember.

## How to use it

1. Read the job description.
2. Pick the matching path in [Reading paths by job title](https://ranjeet-h.github.io/dotnet-angular-interview-book/00-start-here/reading-paths.html).
3. Answer each question out loud before you open the deeper answer.
4. Use Part 20 the night before.

| If the job is | Start with |
| --- | --- |
| .NET backend developer | Parts 1, 2, 5, 6 |
| Angular developer | Parts 8, 7, 9 |
| Full stack .NET and Angular | Parts 1, 5, 6, 7, 8, 9 |
| Tech lead or senior | The full stack parts, then 4, 11, 14, 15, 18 |
| Fresher or 0 to 3 years | Parts 1, 6, 5, 8, 7, 16 |

These are short summaries. The reading paths page has the full order.

**In the top bar:** one button copies the text of the current page. The printer button builds the whole book as one page for printing or saving as PDF. That is large and can take several minutes, so a loading screen with a Close button shows while it works. Use a computer for this. A phone may not manage it.

## Add an interview question

1. Open the page for the topic.
2. Add a `### Qn.` block in the same shape as the other questions. Use the next number.
3. Note the interview in [the interview log](src/00-start-here/interview-log.md).
4. Rebuild the question index and run the checks:

```bash
python3 tools/build_index.py
python3 tools/check/check_pages.py src
```

`build_index.py` regenerates `questions/bank.csv` and the question index from the pages, so edit the pages, not those two files.

Before changing anything, read [how this book is made](docs/how-this-book-is-made.md). To add a whole page, follow [docs/adding-a-page.md](docs/adding-a-page.md). For a new .NET or Angular release, follow [docs/release-checklist.md](docs/release-checklist.md).

## Run and build locally

You need [mdBook](https://rust-lang.github.io/mdBook/) (the deploy workflow uses version 0.4.52) and Python 3.

```bash
git clone https://github.com/ranjeet-h/dotnet-angular-interview-book.git
cd dotnet-angular-interview-book
mdbook serve --open   # live preview
mdbook build          # output in book/
```

## Checks

```bash
python3 -m unittest discover -s tools/check   # tests for the checker
python3 tools/check/check_pages.py src        # page structure and easy English
```

A push to `main` runs both checks, builds the book and publishes it. Pull requests and other branches run the same checks and a build.

## What has been verified

| Area | Status |
| --- | --- |
| Page structure and easy English | Every page passes the checker |
| Output-question puzzles and coding-round solutions | Run, and compared with the stated answers |
| SQL Server samples | 240 of 244 blocks run on SQL Server 2022. Many ran against empty test tables, so this shows they execute, not that every result is right |
| Other code samples | Mostly syntax or compile checks only, not run |
| PostgreSQL and MySQL samples | Not run |
| Version and product facts | Many are not re-checked online. Each page shows a "Checked on" date |

Please confirm important details in the official documentation for your version. This is a study aid. It does not guarantee any interview or job result.

## Contributing

Corrections and real interview questions are welcome.

1. Open an issue, or fork the repository and send a pull request.
2. Follow [the page shapes](docs/page-spec.md) and [the style guide](docs/style-guide.md).
3. Run the two checks above before you push.
4. Do not include company secrets or other people's personal details.

## Repository layout

```text
src/          book pages; SUMMARY.md is the sidebar
theme/        diagrams, copy button and print loading screen
styles/       extra CSS
tools/        page checker, question index and sidebar helpers
docs/         how the book is made, page shapes, style guide, how-to notes
questions/    bank.csv, generated from the pages
book.toml     mdBook settings
.github/      checks and GitHub Pages deploy workflows
```
