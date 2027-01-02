"""Static safeguards for the instructions. See activation-cases.md for host trials."""
from pathlib import Path
import unittest


SKILL = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8")
BOUNDARY = SKILL.split("### 1.", 1)[1].split("### 2.", 1)[0]


class HandoffContract(unittest.TestCase):
    def test_direct_invocation_defaults_to_file(self):
        self.assertIn("Direct invocation exports Markdown by default", SKILL.splitlines()[2])
        self.assertIn("bare `$session-handoff`", BOUNDARY)
        self.assertIn("write one Markdown file by default", BOUNDARY)
        self.assertNotIn("invocation alone does not authorize", SKILL)

    def test_limits_override_invocation(self):
        self.assertIn("even on direct invocation", BOUNDARY)
        for limit in ("read-only", "chat-only", "analysis", "inferred transition"):
            with self.subTest(limit=limit):
                self.assertIn(limit, BOUNDARY)

    def test_verified_absolute_link(self):
        report = SKILL.split("### 6.", 1)[1].split("## Anti-patterns", 1)[0]
        self.assertLess(report.index("Read back"), report.index("clickable Markdown link"))
        self.assertIn("absolute path", report)
        self.assertIn("Never claim success without verification", report)
