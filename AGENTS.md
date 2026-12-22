# AGENTS.md

Guide for coding agents working on this book.

- The book is mdBook. Source pages live in `src/`. The sidebar is `src/SUMMARY.md`.
- Every page follows a shape in `docs/page-spec.md` and the rules in `docs/style-guide.md`.
- Before you finish, run `python3 -m unittest discover -s tools/check` and `python3 tools/check/check_pages.py src`. Both must pass.
- Then run `mdbook build`.
- Write one page at a time and read it through before moving on. Do not generate pages with scripts.
- Never guess API names or version facts. Leave a fact out, or say "check the docs for your version", if you are not sure.
- SQL is T-SQL (SQL Server). Cloud and CI/CD examples use Azure and Azure DevOps.
- New pages go at the end of their part, so existing links keep working.
- After writing a page, run `python3 tools/link_summary.py` to link it in the sidebar.
