import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_index  # noqa: E402

PAGE = """# Enums

> Type: A · Level: Basic · Asked in: backend · Checked on: 2026-12-22

## Interview questions

### Q1. What is an `enum`?
text
```csharp
### Q9. not a question, inside code
```
### Q2. Can an enum be a string?
"""


class BuildIndexTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, "src", "01-csharp"))
        with open(os.path.join(self.root, "src", "01-csharp", "enums.md"), "w") as f:
            f.write(PAGE)
        with open(os.path.join(self.root, "src", "SUMMARY.md"), "w") as f:
            f.write("# Summary\n\n# Part 1. C# language\n\n- [Enums](01-csharp/enums.md)\n")

    def test_collects_questions_with_part_page_and_level(self):
        rows = build_index.collect(self.root)
        self.assertEqual(
            [(r["question"], r["page"], r["level"]) for r in rows],
            [("What is an `enum`?", "01-csharp/enums.md", "Basic"),
             ("Can an enum be a string?", "01-csharp/enums.md", "Basic")],
        )
        self.assertEqual(rows[0]["part"], "Part 1. C# language")

    def test_index_page_links_each_question_to_its_page(self):
        text = build_index.index_page(build_index.collect(self.root))
        self.assertIn("## Part 1. C# language", text)
        self.assertIn("### [Enums](../01-csharp/enums.md)", text)
        self.assertIn("- Can an enum be a string?", text)


if __name__ == "__main__":
    unittest.main()
