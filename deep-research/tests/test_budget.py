"""Guard the direct research instructions independently of the worker template."""
from pathlib import Path
import re
import unittest


SKILL = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8")
DIRECT, WORKERS = SKILL.split("### 2. Gather and verify")[1].split(
    "**Only for authorized delegation:**"
)


class ResearchBudget(unittest.TestCase):
    def test_direct_and_delegated_limits_match(self):
        for mode, text in (("direct", DIRECT), ("delegated", WORKERS)):
            with self.subTest(mode=mode):
                self.assertEqual(
                    re.findall(r"ceiling of (\d+–\d+) searches or tool steps per question", text),
                    ["8–12"],
                )

    def test_direct_stopping_rules(self):
        for rule in ("tighter user limits", "stop sooner when sufficient",
                     "at the cap", "verified findings", "remaining gaps"):
            with self.subTest(rule=rule):
                self.assertIn(rule, DIRECT.lower())
