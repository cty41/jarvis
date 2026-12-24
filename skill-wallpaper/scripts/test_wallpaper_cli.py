import argparse
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import wallpaper_cli as cli


class GenerationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "sample.png"
        self.args = argparse.Namespace(out=self.out, width=960, height=540, apply=False)

    def test_pixels_match_existing_renderer(self):
        for size in [(2560, 1440), (3840, 2160)]:
            path, count = cli.generate(size, self.out)
            entries = cli.art.load_skills()
            self.assertEqual(count, 8)
            self.assertEqual(entries[0]["name"], "answer-export")
            with cli.art.Image.open(path) as image:
                self.assertEqual(image.tobytes(), cli.art.render(entries, size).tobytes())

    def test_explicit_size_never_needs_desktop(self):
        self.out.write_bytes(b"keep")
        with patch.object(cli, "desktop") as desktop:
            report, code = cli.run(self.args)
            self.assertFalse(desktop.mock_calls)
        self.assertEqual(code, 0)
        self.assertEqual(Path(report["path"]).name, "sample (1).png")
        self.assertEqual(self.out.read_bytes(), b"keep")

    def test_primary_and_mixed_sizes(self):
        self.args.width = self.args.height = None
        screens = ((0, 0, 960, 540, 1), (-1280, 0, 1280, 720, 2))
        with patch.object(cli.desktop, "monitors", return_value=screens), patch.object(cli.desktop, "set_background") as setter:
            self.assertEqual(cli.run(self.args)[0]["size"], (960, 540))
            self.args.apply = True
            report, status = cli.run(self.args)
            self.assertEqual(status, 2)
            self.assertTrue(Path(report["path"]).is_file())
            setter.assert_not_called()

    def test_detection_failure_and_partial_size(self):
        self.args.width = None
        with self.assertRaises(ValueError):
            cli.run(self.args)
        self.args.height = None
        with patch.object(cli.desktop, "monitors", side_effect=OSError), self.assertRaises(OSError):
            cli.run(self.args)
        self.assertFalse(self.out.exists())

    def test_invalid_inputs(self):
        for size, path in [((0, 0), self.out), ((960, 540), cli.ROOT / "blocked.png"),
                           ((320, 800), self.out), ((960, 540), self.out.with_suffix(".jpg"))]:
            with self.subTest(size=size), self.assertRaises(ValueError):
                cli.generate(size, path)
        for key, value in [("Image", None), ("FONT_CANDIDATES", {"mono": [], "cjk": []})]:
            with patch.object(cli.art, key, value), self.assertRaises((RuntimeError, OSError)):
                cli.generate((960, 540), self.out)

    def test_bad_index_and_alias(self):
        with patch.object(cli.art, "REPO_ROOT", self.out.parent), self.assertRaises(OSError):
            cli.generate((960, 540), self.out)
        for name in ("answer-to-pdf", "grill-me"):
            with self.assertRaises(ValueError):
                cli.art.validate_primary_names([{"name": name}])
        with self.assertRaises(ValueError):
            cli.check_layout([{"name": "W" * 80, "trigger": "short"}], (960, 540))

    def test_corrupt_render_never_applied(self):
        self.args.apply = True
        with patch.object(cli.art, "render", side_effect=lambda e, s, p: p.write_bytes(b"bad")),                 patch.object(cli.desktop, "apply") as apply,                 patch.object(cli.desktop, "monitors", return_value=()), self.assertRaises(OSError):
            cli.run(self.args)
        apply.assert_not_called()
        self.assertFalse(self.out.exists())
