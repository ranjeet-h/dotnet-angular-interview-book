"""Tests for check_pages.py. Run: python3 -m unittest discover -s tools/check"""
import datetime
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_pages as cp  # noqa: E402

TODAY = datetime.date(2026, 12, 22)

GOOD_A = """# Dependency injection

> Type: A · Level: Mid · Asked in: backend · Checked on: 2026-12-22

## Why this exists
A class makes its own helpers. Then you cannot test it.

## The idea in plain words
A chef gets vegetables from the manager.

## How it works
The container builds objects for you.

## Code you would write at work
```csharp
var x = 1;
```

## Version notes
| Version | Note |
| --- | --- |
| .NET 10 | Built in. |

## Interview questions
### Q1. What is it?
It is a way to pass helpers in.

## Mistakes in real projects
People make everything a singleton.

## Compare with
It is not the same as a service locator.

## Where I used this
Write your own story here.

## Remember this
Pass helpers in. Do not create them inside.
"""


def page(text):
    return cp.check_text(text, path="x.md", today=TODAY)


class MetaLineTests(unittest.TestCase):
    def test_good_page_has_no_errors(self):
        result = page(GOOD_A)
        self.assertEqual(result.errors, [])

    def test_missing_meta_line_is_an_error(self):
        text = GOOD_A.replace("> Type: A · Level: Mid · Asked in: backend · Checked on: 2026-12-22\n", "")
        self.assertTrue(any("meta line" in e for e in page(text).errors))

    def test_unknown_level_is_an_error(self):
        text = GOOD_A.replace("Level: Mid", "Level: Expert")
        self.assertTrue(any("Level" in e for e in page(text).errors))

    def test_old_checked_on_date_is_a_warning(self):
        text = GOOD_A.replace("Checked on: 2026-12-22", "Checked on: 2025-01-01")
        result = page(text)
        self.assertEqual(result.errors, [])
        self.assertTrue(any("older than" in w for w in result.warnings))


class HeadingTests(unittest.TestCase):
    def test_missing_heading_is_an_error(self):
        text = GOOD_A.replace("## Compare with\n", "")
        self.assertTrue(any("Compare with" in e for e in page(text).errors))

    def test_wrong_order_is_an_error(self):
        text = GOOD_A.replace("## Why this exists", "## TEMP").replace(
            "## The idea in plain words", "## Why this exists").replace("## TEMP", "## The idea in plain words")
        self.assertTrue(any("order" in e for e in page(text).errors))

    def test_guide_pages_need_no_fixed_headings(self):
        text = "# Glossary\n\n> Type: Guide · Checked on: 2026-12-22\n\nA word list.\n"
        self.assertEqual(page(text).errors, [])


class LanguageTests(unittest.TestCase):
    def test_banned_filler_is_an_error(self):
        text = GOOD_A.replace("People make everything a singleton.", "Obviously people make everything a singleton.")
        self.assertTrue(any("obviously" in e.lower() for e in page(text).errors))

    def test_banned_word_inside_code_is_ignored(self):
        text = GOOD_A.replace("var x = 1;", "// simply set x\nvar x = 1;")
        self.assertEqual(page(text).errors, [])

    def test_sentence_over_25_words_is_an_error(self):
        long = " ".join(["word"] * 26) + "."
        text = GOOD_A.replace("People make everything a singleton.", long)
        self.assertTrue(any("25 words" in e for e in page(text).errors))

    def test_high_average_sentence_length_is_an_error(self):
        sentence = " ".join(["word"] * 20) + ". "
        body = "# T\n\n> Type: Guide · Checked on: 2026-12-22\n\n" + sentence * 10
        self.assertTrue(any("average" in e for e in page(body).errors))

    def test_tables_and_code_are_not_counted_as_prose(self):
        prose = cp.prose_of("Text here.\n\n| a | b |\n| --- | --- |\n| long cell words |\n\n```\ncode line\n```\n")
        self.assertIn("Text here.", prose)
        self.assertNotIn("long cell", prose)
        self.assertNotIn("code line", prose)


class ReadabilityTests(unittest.TestCase):
    def test_syllable_counts(self):
        self.assertEqual(cp.syllables("cat"), 1)
        self.assertEqual(cp.syllables("table"), 2)
        self.assertEqual(cp.syllables("dependency"), 4)

    def test_easy_text_scores_high(self):
        self.assertGreater(cp.flesch("The cat sat on the mat. It was a good day."), 80)

    def test_low_score_is_a_warning_not_an_error(self):
        hard = ("Asynchronous serialization infrastructure necessitates "
                "comprehensive configuration documentation. ") * 5
        body = "# T\n\n> Type: Guide · Checked on: 2026-12-22\n\n" + hard
        result = page(body)
        self.assertTrue(any("readability" in w for w in result.warnings))
        self.assertFalse(any("readability" in e for e in result.errors))


class RunTests(unittest.TestCase):
    def test_run_returns_nonzero_when_a_page_fails(self):
        with tempfile.TemporaryDirectory() as root:
            with open(os.path.join(root, "bad.md"), "w", encoding="utf-8") as f:
                f.write("# No meta line\n\nText.\n")
            with open(os.path.join(root, "SUMMARY.md"), "w", encoding="utf-8") as f:
                f.write("# Summary\n")
            self.assertEqual(cp.run(root, today=TODAY, quiet=True), 1)

    def test_run_returns_zero_for_good_pages(self):
        with tempfile.TemporaryDirectory() as root:
            with open(os.path.join(root, "good.md"), "w", encoding="utf-8") as f:
                f.write(GOOD_A)
            self.assertEqual(cp.run(root, today=TODAY, quiet=True), 0)


if __name__ == "__main__":
    unittest.main()
