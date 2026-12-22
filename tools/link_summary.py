#!/usr/bin/env python3
"""Turn draft sidebar entries into links once their page exists.

The planned path of every page is in docs/pages.tsv. Run from the repo root:
    python3 tools/link_summary.py
"""
import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
paths = {}
with open(os.path.join(ROOT, "docs", "pages.tsv"), encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        paths[(row["part"], row["title"])] = row["path"]

summary = os.path.join(ROOT, "src", "SUMMARY.md")
out, part, linked, drafts = [], None, 0, 0
for line in open(summary, encoding="utf-8"):
    m = re.match(r"# Part (\d+)\.", line)
    if m:
        part = m.group(1)
    m = re.match(r"^(\s*)- \[(.+)\]\(\)\s*$", line)
    if m and part is not None:
        indent, title = m.groups()
        path = paths.get((part, title))
        if path and os.path.exists(os.path.join(ROOT, "src", path)):
            line = f"{indent}- [{title}]({path})\n"
            linked += 1
        else:
            drafts += 1
    out.append(line)
with open(summary, "w", encoding="utf-8") as f:
    f.writelines(out)
print(f"linked {linked} new pages; {drafts} entries still drafts or group labels")
