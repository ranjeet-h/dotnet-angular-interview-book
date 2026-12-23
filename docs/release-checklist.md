# Release checklist: a new .NET or Angular version

.NET and C# ship a new version every November. Angular now ships one major version a year.

1. Read the official "What's new" page and the breaking changes list.
2. Add a page to Part 19 for the new version, in the Guide shape used by the other version pages. Only state facts from the official notes.
3. Search the book for the topics that changed: `grep -ril "<feature>" src`.
4. On each affected page, add a row to the Version notes table. Do not rewrite the page.
5. Update the support dates on `src/02-dotnet-runtime/support-lifecycle-lts-sts-and-end-of-support-dates.md`.
6. Update the "Checked on" date on pages whose facts you checked.
7. Run `python3 tools/build_index.py`, the tests, the checker and `mdbook build`.
8. Add a `CHANGELOG.md` entry.

The checker warns when a page's "Checked on" date is more than 12 months old. Clear those warnings once a year.
