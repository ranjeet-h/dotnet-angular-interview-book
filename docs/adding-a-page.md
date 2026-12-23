# Adding a page or a question

Read [how-this-book-is-made.md](how-this-book-is-made.md) first.

## Add a question from a real interview

1. Add a row to the log in `src/00-start-here/interview-log.md`. It keeps the date and where the question came from.
2. Open the page for the topic. If it already has a similar question, add the new one as a follow-up. If not, add a new `### Qn.` block in the same shape as the others.
3. Run `python3 tools/build_index.py`. It rewrites the question index and `questions/bank.csv`.
4. Run `python3 tools/check/check_pages.py src/<page>` until it reports 0 errors.
5. Add one line to `CHANGELOG.md`.

## Add a new page

1. Pick the part. Add `- [Title](folder/file-name.md)` at the end of that part in `src/SUMMARY.md`. Use lower case words and hyphens in the file name.
2. Add a row to `docs/pages.tsv`. The columns are separated by tabs: part, group, order, title, path, status. Use the next free order number.
3. Write the page in the right shape from [page-spec.md](page-spec.md), following [style-guide.md](style-guide.md).
4. Run `python3 tools/build_index.py`, then the tests and the checker.
5. Run `mdbook build`. It fails if the sidebar links to a missing file.
6. Add one line to `CHANGELOG.md`.

`tools/link_summary.py` is only for planned pages. It turns a `- [Title]()` draft entry into a link once the file in `pages.tsv` exists.

Do not rename or move a page that exists. Old links would break.
