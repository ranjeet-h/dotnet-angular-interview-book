# Adding a page or a question

## Add a question from a real interview

1. Add a row to the log in `src/00-start-here/interview-log.md`.
2. Add a row to `questions/bank.csv`: id, the question in clear English, part, page path, level, source (for example "interview 2027-01"), date added.
3. Open the page. If it already has a similar question, add the new one as a follow-up. If not, add a new `### Qn.` block in the same shape as the others.
4. Run `python3 tools/check/check_pages.py src/<page>` until it reports 0 errors.
5. Add one line to `CHANGELOG.md`.

## Add a new page

1. Pick the part. Add the page at the end of that part in `src/SUMMARY.md`, so existing links do not break.
2. Add a row to `docs/pages.tsv` with the part, title and path.
3. Write the page in the right shape from `docs/page-spec.md`, following `docs/style-guide.md`.
4. Run the checker, then `mdbook build`.
5. Add one line to `CHANGELOG.md`.
