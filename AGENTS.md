# AGENTS.md

Guide for coding agents working on this book.

**Read `docs/how-this-book-is-made.md` first.** It holds the goal, the rules, the structure and what is verified.

- The book is mdBook. Source pages live in `src/`. The sidebar is `src/SUMMARY.md`.
- Every page follows a shape in `docs/page-spec.md` and the rules in `docs/style-guide.md`.
- To add a question or a page, follow `docs/adding-a-page.md`.
- Before you finish, run `python3 tools/build_index.py`, `python3 -m unittest discover -s tools/check` and `python3 tools/check/check_pages.py src`. The last two must pass.
- Then run `mdbook build`. If you cannot, say so. The deploy workflow builds the book.
- Never edit `questions/bank.csv` or `src/20-revision/question-index.md` by hand. The script writes them.
- Write one page at a time and read it through before moving on. Do not generate page text with scripts.
- Never guess API names or version facts. Leave a fact out, or say "check the docs for your version", if you are not sure.
- SQL is T-SQL (SQL Server). Cloud and CI/CD examples use Azure and Azure DevOps.
- New pages go at the end of their part, so existing links keep working.
- The repository is public. Add no secrets, personal details or copied text. Promise no job or interview result.
- If you touch `theme/`, run the print and diagram tests in `docs/how-this-book-is-made.md`.
