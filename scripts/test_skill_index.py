import json
from pathlib import Path
import tempfile
import unittest

from build_skill_index import ROOT, build, distinct, review


class IndexTests(unittest.TestCase):
    def test_current_and_stable(self):
        self.assertEqual(build(), (ROOT / "skills-index.md").read_text(encoding="utf-8"))
        self.assertEqual(build(), build())
        self.assertRaises(ValueError, distinct, [("one", 1), ("one", 2)])

    def test_isolated_catalog(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            scripts = root / "scripts"
            scripts.mkdir()
            for name in ("one", "two"):
                (root / name).mkdir()
                (root / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Sample\n---\n")
            (scripts / "install-skills.json").write_text('{"defaultSkills":["one"],"scopeGuardSkills":["two"]}')
            data = {"Think": {"one": "First"}, "aliases": {"two": ["one", "old"]}}
            def run():
                (scripts / "skill-index.json").write_text(json.dumps(data))
                return build(root)
            review(root, "one")
            review(root, "two")
            self.assertIn("two", run())
            alias = root / "two/SKILL.md"
            alias.write_text(alias.read_text().replace("Sample", ">-\n  New behavior"))
            with self.assertRaisesRegex(ValueError, "two"):
                run()
            review(root, "two")
            self.assertIn("two", run())
            alias.write_text(alias.read_text() + "Body only\n")
            self.assertIn("two", run())
            for bad in ("two", "nonexistent"):
                data["aliases"]["two"][0] = bad
                self.assertRaises(ValueError, run)
            data["aliases"]["two"][0] = "one"
            data["Other"] = {"one": "again"}
            self.assertRaises(ValueError, run)
            del data["Other"]
            (root / "one/SKILL.md").write_text("name: renamed")
            self.assertRaises(ValueError, run)
            (root / "one/SKILL.md").unlink()
            self.assertRaises(ValueError, run)


if __name__ == "__main__":
    unittest.main()
