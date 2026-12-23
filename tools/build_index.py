#!/usr/bin/env python3
"""Build the question index page and questions/bank.csv from every page.

Run from the repo root after adding or changing pages:
    python3 tools/build_index.py
"""
import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = "20-revision/question-index.md"
CHECKED = "2026-12-23"
FIELDS = ["id", "question", "part", "page", "level", "source", "date_added"]


def collect(root):
    """Return one row per '### Q<n>.' heading, in sidebar order."""
    rows, part = [], ""
    with open(os.path.join(root, "src", "SUMMARY.md"), encoding="utf-8") as f:
        summary = f.read().splitlines()
    for line in summary:
        if line.startswith("# Part "):
            part = line[2:].strip()
            continue
        m = re.match(r"\s*- \[(.+)\]\((.+\.md)\)\s*$", line)
        if not m or m.group(2) == INDEX:
            continue
        title, page = m.groups()
        with open(os.path.join(root, "src", page), encoding="utf-8") as f:
            text = f.read()
        level = re.search(r"^>.*Level:\s*([A-Za-z]+)", text, re.M)
        in_code = False
        for row in text.splitlines():
            if row.lstrip().startswith("```"):
                in_code = not in_code
                continue
            q = None if in_code else re.match(r"###\s+Q\d+\.\s+(.+)", row)
            if q:
                rows.append({
                    "id": len(rows) + 1,
                    "question": q.group(1).strip(),
                    "part": part,
                    "title": title,
                    "page": page,
                    "level": level.group(1) if level else "",
                    "source": "book",
                    "date_added": CHECKED,
                })
    return rows


def index_page(rows):
    out = [
        "# Question index",
        "",
        f"> Type: Guide · Checked on: {CHECKED}",
        "",
        "Every interview question in the book. Open the page title to read the answers.",
    ]
    part = page = None
    for r in rows:
        if r["part"] != part:
            part = r["part"]
            out += ["", f"## {part}"]
        if r["page"] != page:
            page = r["page"]
            out += ["", f"### [{r['title']}](../{page})", ""]
        out.append(f"- {r['question']}")
    return "\n".join(out) + "\n"


def main():
    rows = collect(ROOT)
    os.makedirs(os.path.join(ROOT, "src", "20-revision"), exist_ok=True)
    with open(os.path.join(ROOT, "src", INDEX), "w", encoding="utf-8") as f:
        f.write(index_page(rows))
    with open(os.path.join(ROOT, "questions", "bank.csv"), "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} questions indexed")


if __name__ == "__main__":
    main()
