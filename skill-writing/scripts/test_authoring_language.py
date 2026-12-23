"""Guard Jarvis operational Markdown while preserving reviewed localized data."""
import json
import unicodedata
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def literals(text):
    # Count occurrences so copying an approved phrase also requires review.
    chars = (c if c.isalpha() and "LATIN" not in unicodedata.name(c, "")
             else " " for c in text)
    return Counter("".join(chars).split())


def inventory():
    found = {}
    for entry in sorted(ROOT.glob("*/SKILL.md")):
        for path in sorted(entry.parent.rglob("*.md")):
            if path.name.lower().split(".")[0] == "readme":
                continue  # Human documentation may be translated.
            counts = literals(path.read_text(encoding="utf-8"))
            if counts:
                found[path.relative_to(ROOT).as_posix()] = counts
    return found


class AuthoringLanguageTests(unittest.TestCase):
    def test_reviewed_literals_by_file(self):
        expected = json.loads((HERE / "localized-literals.json").read_text(encoding="utf-8"))
        actual = inventory()
        for path in sorted(expected.keys() | actual.keys()):
            with self.subTest(path=path):
                self.assertDictEqual(expected.get(path, {}), dict(actual.get(path, {})),
                                     "Use English for instructions. Review localized data individually.")

    def test_english_and_unicode_punctuation(self):
        self.assertEqual(literals("Check the user's résumé → continue."), {})

    def test_repeated_and_embedded_text_is_visible(self):
        self.assertEqual(literals('Use “记一下” or `记一下`.\n~~~\n先执行\n~~~'),
                         {"记一下": 2, "先执行": 1})
