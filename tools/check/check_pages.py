#!/usr/bin/env python3
"""Check every page of the book for structure and easy English.

Errors fail the build. Warnings are printed but do not fail.

Run from the repo root:
    python3 tools/check/check_pages.py            # checks src/
    python3 tools/check/check_pages.py src/07-angular
Tests:
    python3 -m unittest discover -s tools/check
"""
import datetime
import os
import re
import sys
from dataclasses import dataclass, field

LEVELS = {"Basic", "Mid", "Senior"}

# Required "##" headings per page type, in order.
HEADINGS = {
    "A": ["Why this exists", "The idea in plain words", "How it works",
          "Code you would write at work", "Version notes", "Interview questions",
          "Mistakes in real projects", "Compare with", "Where I used this",
          "Remember this"],
    "B": ["What the interviewer is checking", "Think before you code", "Solution",
          "Dry run", "Edge cases", "Follow-up versions", "Remember this"],
    "C": ["The code", "The answer", "Step by step", "What it tests",
          "Why people get it wrong", "Remember this"],
    "D": ["Ask first", "The key decision", "Big picture diagram",
          "Choices and trade-offs", "Deep dive", "What can fail",
          "Good vs average answer", "Remember this"],
    "F": ["What they want to hear", "Answer shape (STAR)", "Sample answer",
          "Your story (fill in)", "Follow-ups", "Answers to avoid"],
    "Guide": [],
}

BANNED = ["simply", "obviously", "it is worth noting", "in conclusion",
          "needless to say", "basically", "of course", "trivially",
          "as we all know", "it goes without saying"]

MAX_WORDS = 25          # error above this, per sentence
MAX_AVERAGE = 15.0      # error above this, per page
FLESCH_WARN = 50.0      # warning below this (target is 60)
STALE_DAYS = 365        # warning when "Checked on" is older than this

META_RE = re.compile(r"^>\s*Type:\s*(?P<type>[A-Za-z]+)(?P<rest>.*)$", re.M)
DATE_RE = re.compile(r"Checked on:\s*(\d{4}-\d{2}-\d{2})")
LEVEL_RE = re.compile(r"Level:\s*([A-Za-z]+)")


@dataclass
class Result:
    path: str
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


def prose_of(text):
    """Return only the running prose: no code, tables, headings, quotes, HTML or link targets."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if (not stripped or stripped.startswith("|") or stripped.startswith("#")
                or stripped.startswith(">") or stripped.startswith("<")):
            continue
        stripped = re.sub(r"^([-*]|\d+\.)\s+", "", stripped)  # list markers
        lines.append(stripped)
    prose = "\n".join(lines)
    prose = re.sub(r"`[^`]*`", "code", prose)                 # inline code counts as one word
    prose = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", prose)   # keep link text only
    prose = re.sub(r"<[^>]+>", " ", prose)
    prose = re.sub(r"[*_]{1,3}", "", prose)
    return prose


def sentences_of(prose):
    parts = []
    for line in prose.split("\n"):
        # A list item or line without a full stop still counts as one sentence.
        for piece in re.split(r"(?<=[.!?])\s+", line):
            piece = piece.strip()
            if piece:
                parts.append(piece)
    return parts


def words_of(sentence):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’#+.-]*", sentence)


def syllables(word):
    word = word.lower()
    word = re.sub(r"[^a-z]", "", word)
    if not word:
        return 1
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and not word.endswith("le") and count > 1:
        count -= 1
    if word.endswith("le") and len(word) > 2 and word[-3] not in "aeiouy":
        pass  # "table": the "le" is its own syllable, already counted
    return max(count, 1)


def flesch(prose):
    sents = sentences_of(prose)
    words = [w for s in sents for w in words_of(s)]
    if not sents or not words:
        return 100.0
    syl = sum(syllables(w) for w in words)
    return 206.835 - 1.015 * (len(words) / len(sents)) - 84.6 * (syl / len(words))


def check_text(text, path="", today=None):
    today = today or datetime.date.today()
    result = Result(path)

    meta = META_RE.search(text)
    if not meta:
        result.errors.append("missing meta line, for example: "
                             "> Type: A · Level: Mid · Asked in: backend · Checked on: 2026-12-22")
        page_type = None
    else:
        page_type = meta.group("type")
        line = meta.group(0)
        if page_type not in HEADINGS:
            result.errors.append(f"unknown Type '{page_type}' (use A, B, C, D, F or Guide)")
        if page_type != "Guide":
            level = LEVEL_RE.search(line)
            if not level or level.group(1) not in LEVELS:
                result.errors.append("Level must be Basic, Mid or Senior")
        date = DATE_RE.search(line)
        if not date:
            result.errors.append("meta line needs 'Checked on: YYYY-MM-DD'")
        else:
            checked = datetime.date.fromisoformat(date.group(1))
            if (today - checked).days > STALE_DAYS:
                result.warnings.append(f"Checked on {checked} is older than {STALE_DAYS} days; re-check version facts")

    if page_type in HEADINGS:
        found = re.findall(r"^## (.+?)\s*$", re.sub(r"```.*?```", "", text, flags=re.S), re.M)
        required = HEADINGS[page_type]
        missing = [h for h in required if h not in found]
        for h in missing:
            result.errors.append(f"missing heading '## {h}'")
        if not missing:
            order = [found.index(h) for h in required]
            if order != sorted(order):
                result.errors.append(f"headings are out of order; expected: {', '.join(required)}")

    prose = prose_of(text)
    lowered = prose.lower()
    for phrase in BANNED:
        if re.search(r"\b" + re.escape(phrase) + r"\b", lowered):
            result.errors.append(f"filler phrase '{phrase}'")

    sents = sentences_of(prose)
    lengths = [len(words_of(s)) for s in sents]
    for s, n in zip(sents, lengths):
        if n > MAX_WORDS:
            result.errors.append(f"sentence has {n} words, more than {MAX_WORDS} words: '{s[:70]}...'")
    if lengths:
        average = sum(lengths) / len(lengths)
        if average > MAX_AVERAGE:
            result.errors.append(f"average sentence length is {average:.1f} words (limit {MAX_AVERAGE:.0f})")

    score = flesch(prose)
    if score < FLESCH_WARN:
        result.warnings.append(f"readability score {score:.0f} is below {FLESCH_WARN:.0f} (target 60)")
    return result


def page_files(root):
    if os.path.isfile(root):
        yield root
        return
    for folder, _, files in os.walk(root):
        for name in sorted(files):
            if name.endswith(".md") and name != "SUMMARY.md":
                yield os.path.join(folder, name)


def run(root="src", today=None, quiet=False):
    failed = 0
    for path in page_files(root):
        with open(path, encoding="utf-8") as f:
            result = check_text(f.read(), path, today)
        if not quiet:
            for e in result.errors:
                print(f"ERROR {path}: {e}")
            for w in result.warnings:
                print(f"warn  {path}: {w}")
        if result.errors:
            failed += 1
    if not quiet:
        print(f"{failed} page(s) with errors")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else "src"))
