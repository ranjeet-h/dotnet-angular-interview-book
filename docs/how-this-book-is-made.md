# How this book is made, and how to change it

Read this file first. It is for any person or coding agent who adds to or changes the book.

It records how the book was built in December 2026. The other files in `docs/` hold the detail.

| File | What it holds |
| --- | --- |
| This file | Goal, rules, structure, workflow, checks, what is verified |
| [page-spec.md](page-spec.md) | The exact shape of each page type |
| [style-guide.md](style-guide.md) | Easy English rules |
| [adding-a-page.md](adding-a-page.md) | Steps to add a question or a page |
| [release-checklist.md](release-checklist.md) | What to do when .NET or Angular ships a new version |
| [pages.tsv](pages.tsv) | Every page with its part and path |

## The goal

A reader should be able to open this book and get ready for a .NET and Angular interview.

- It is a reference book, not a course. Any page can be read on its own, at any time.
- It does not depend on a study plan, a start date or weekly hours.
- It covers every version, not only the newest one.
- It keeps growing.

The book helps a reader prepare. It cannot guarantee a job or an interview result. Never write such a promise in the book or the README.

## Rules the book was built under

Follow all of these. They came from the owner's requests and from the first plan.

1. **Easy English.** Short sentences and common words. Explain each technical word.
2. **Cover every topic an interviewer may ask** a .NET and Angular full stack developer.
3. **Write for about 6 years of experience**, and also serve freshers and senior or lead rounds. Each page has a level: Basic, Mid or Senior.
4. **Cover old and new versions:** .NET Framework 4.x to the newest .NET, and AngularJS to the newest Angular. Many readers still work on .NET Framework.
5. **SQL is SQL Server (T-SQL).** Cloud and CI/CD examples use Azure and Azure DevOps.
6. **No thin pages.** A page must be useful enough to answer the interview on its topic.
7. **Be correct.** Never guess an API name, a flag, a date or a version fact. Leave it out, or tell the reader to check the docs for their version.
8. **Write one page at a time and read it through.** Do not generate page text with scripts. Scripts may only build the sidebar links, the question index and the checks.
9. **Do not change what you were not asked to change.**
10. **This repository is public.** No company secrets, no names or personal details of real people, no private chats. Do not copy text from books, courses or question files.

## How the content was planned

- A written plan came first, with a list of parts and pages. The owner reviewed it before the build.
- The page shapes follow an earlier interview book by the same author.
- The topic list was checked against common .NET and Angular interview questions.
- Concepts come first and versions second. A page explains an idea once. Its "Version notes" table shows how each version differs. A new release adds a row, not a new page.
- Classic .NET Framework has its own part, because many teams still run it.
- Each major version also has a short page in Part 19.
- Every answer has two layers: a 30-second spoken answer, then the deeper answer and follow-ups.

## Parts

Parts go from the language, to the platform, to the stack, then to design, rounds and revision.

| Part | Folder | Topic |
| --- | --- | --- |
| 0 | `00-start-here` | How to use the book, reading paths, rounds, glossary, interview log |
| 1 | `01-csharp` | C# language |
| 2 | `02-dotnet-runtime` | .NET runtime and platform |
| 3 | `03-classic-dotnet-framework` | .NET Framework 4.x |
| 4 | `04-moving-to-modern-dotnet` | Moving to modern .NET |
| 5 | `05-aspnet-core` | ASP.NET Core |
| 6 | `06-data` | SQL Server, ADO.NET, Entity Framework, Redis, NoSQL |
| 7 | `07-angular` | Angular, RxJS, AngularJS |
| 8 | `08-web-basics` | Web, JavaScript, TypeScript |
| 9 | `09-full-stack` | Full stack end to end |
| 10 | `10-testing` | Testing and quality |
| 11 | `11-design-architecture` | Design principles, patterns, architecture |
| 12 | `12-cloud-devops` | Azure, DevOps, deployment |
| 13 | `13-security` | Security |
| 14 | `14-troubleshooting` | Performance and production problems |
| 15 | `15-system-design` | System design and low-level design |
| 16 | `16-coding-round` | Coding round in C# |
| 17 | `17-behavioural` | Behavioural, managerial and HR rounds |
| 18 | `18-lead-architect` | Tech lead and architect rounds |
| 19 | `19-versions` | Versions and what is new |
| 20 | `20-revision` | Cheat sheets, mock interviews, question index |

## Page types and how deep to go

The exact headings are in [page-spec.md](page-spec.md). The checker fails the build when a required heading is missing.

| Type | Used for | Usual depth today |
| --- | --- | --- |
| A, concept | Most topic pages | 6 to 11 questions, about 2,000 words or more |
| B, coding problem | Coding rounds and machine coding | 3 to 6 problems with solution and dry run |
| C, output question | "What does this print?" | 4 to 8 puzzles |
| D, scenario or design | Troubleshooting and system design | About 1,200 words or more, plus extra questions |
| F, behavioural | Behavioural and lead rounds | About 1,200 words or more, with sample answers |
| Guide | Start here, version pages, cheat sheets | Free shape |

Some Part 13 to 18 pages are shorter than older concept pages. That is fine when the page answers its topic fully.

## How to write a good question

- Ask it the way an interviewer says it, in clear English.
- Start with **Say this first**: 2 or 3 sentences the reader can say in 30 seconds.
- Put the longer answer inside `<details>`. Add a small example when it helps.
- Add likely **Follow-ups**, and one wrong answer to avoid, with the reason.
- Prefer "why", "what went wrong" and "which would you choose" over plain definitions.
- Use the heading form `### Q1. Question?`. Only this form reaches the question index. Number questions in order on each page.

Pages with `## Problem N` or `## Puzzle N` headings do not appear in the index. Neither do behavioural pages without `### Qn.` headings.

## How to change the book

1. Read the page you will change, and one good page of the same type.
2. Search the book first, so you do not add the same thing twice: `grep -ril "your topic" src`.
3. Make the change. For a new page, follow [adding-a-page.md](adding-a-page.md).
4. Check facts against official documentation. Update "Checked on" only for facts you really checked.
5. Run any code you add, when you can. If you cannot, say so in your report.
6. Read the page once more as the reader would.
7. Rebuild the index and run the checks (below).
8. Add a line to `CHANGELOG.md`.

## Checks

```bash
python3 tools/build_index.py                  # question index and questions/bank.csv
python3 -m unittest discover -s tools/check   # tests for the tools
python3 tools/check/check_pages.py src        # structure and easy English
mdbook build                                  # version 0.4.52
```

- `build_index.py` overwrites `src/20-revision/question-index.md` and `questions/bank.csv`. Never edit those by hand.
- It stamps a fixed date, set by `CHECKED` near the top of the script.
- The checker fails on long sentences, filler words and missing headings.
- The checker warns when a "Checked on" date is more than 12 months old.

## Publishing

- A push to `main` runs the tests and the checker, builds the book and deploys it to GitHub Pages.
- Pull requests and other branches run the checks and a build, with no deploy.
- After a push, check that the workflow run passed. The live site can show the old version for about 10 minutes.

## The top bar buttons

Both live in `theme/head.hbs`. Diagrams are handled in `theme/mermaid-init.js`.

**Copy** copies the text of the current page.

**Print** opens `print.html`, which holds the whole book. It is very large, so keep these behaviours:

- The loading screen appears only after a reader taps Print. It has a Close button.
- Refreshing `print.html`, or opening a copied link to it, goes to the welcome page instead.
- Reaching `print.html` from inside the book shows the page with a bar to go back or print.
- mdBook's own automatic print on that page is switched off.
- Diagrams on that page are drawn as they scroll into view, or one by one before printing.
- Ordinary pages never show the loading screen.

The scripts depend on how mdBook 0.4.52 builds `print.html`. If you upgrade mdBook or touch these files, test all of this again:

1. Open and refresh an ordinary page. No loading screen.
2. Type the `print.html` address into a new tab. You land on the welcome page.
3. Tap Print. The loading screen shows. Close takes you back.
4. Change the colour theme on a page with a diagram. The diagram redraws.

Printing the whole book on a phone is not realistic. Use a computer.
The page takes a long time just to load, and Close may not respond during that time.
The browser's back button still works.

## What has been verified, and what has not

| Area | Status in December 2026 |
| --- | --- |
| Structure and easy English | Every page passes the checker |
| Review | Automated checks on all pages, then a read-through of Parts 1 to 20 with fixes. The generated question index was not reviewed |
| Output puzzles and coding-round solutions | Run and compared with the stated answers |
| CRUD API coding round and its tests | Compiled and run against SQL Server 2022 |
| SQL Server samples | 240 of 244 blocks ran on SQL Server 2022. Many ran against empty tables |
| Other code samples | Mostly syntax or compile checks, not run |
| PostgreSQL and MySQL samples | Not run |
| Version and product facts | Many not re-checked online. Treat licensing and support dates with care |
| Print screen | Tested in a headless browser with phone emulation, on a test copy of the print page. Not tested on a real phone |

The scripts used to run the code samples are not in this repository.

## Known gaps

- The first plan had two sample apps that build in CI. They were not built.
- Pages do not link to the glossary.
- The repository has no license file. Only the owner can choose one.
