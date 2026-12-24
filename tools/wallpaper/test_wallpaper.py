import tempfile
import unittest
from pathlib import Path

import wallpaper

HAS_PILLOW = wallpaper.Image is not None


class LoadSkillsTests(unittest.TestCase):
    def test_default_file_lists_eight_skills_in_order(self):
        entries = wallpaper.load_skills()
        self.assertEqual(
            [entry["name"] for entry in entries],
            [
                "answer-export",
                "brainstorming",
                "deep-research",
                "eli5",
                "plan-plain",
                "scope-guard",
                "session-handoff",
                "skill-writing",
            ],
        )

    def test_every_entry_has_a_trigger(self):
        for entry in wallpaper.load_skills():
            self.assertTrue(entry["trigger"].strip(), entry["name"])


class ValidateSkillsTests(unittest.TestCase):
    def test_default_wallpaper_rejects_alias_and_retired_name(self):
        for name in ("grill-me", "answer-to-pdf"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "primary skill"):
                wallpaper.validate_primary_names([{"name": name}])

    def test_custom_wallpaper_can_use_an_installed_alias(self):
        wallpaper.validate_skills([{"name": "grill-me", "trigger": "Interview"}])

    def test_shipped_entries_match_the_repository(self):
        wallpaper.validate_skills(wallpaper.load_skills())

    def test_unknown_skill_is_rejected(self):
        with self.assertRaises(ValueError) as caught:
            wallpaper.validate_skills([{"name": "not-a-skill", "trigger": "x"}])
        self.assertIn("not-a-skill", str(caught.exception))

    def test_duplicate_is_rejected(self):
        entries = [{"name": "eli5", "trigger": "a"}, {"name": "eli5", "trigger": "b"}]
        with self.assertRaises(ValueError):
            wallpaper.validate_skills(entries)

    def test_missing_trigger_is_rejected(self):
        with self.assertRaises(ValueError):
            wallpaper.validate_skills([{"name": "eli5", "trigger": "   "}])

    def test_overlong_trigger_is_rejected(self):
        with self.assertRaises(ValueError):
            wallpaper.validate_skills([{"name": "eli5", "trigger": "字" * (wallpaper.MAX_TRIGGER_CHARS + 1)}])


class FontTests(unittest.TestCase):
    def test_missing_candidates_raise_with_candidate_list(self):
        with self.assertRaises(FileNotFoundError) as caught:
            wallpaper.resolve_font_path("cjk", ["/nonexistent/a.ttf", "/nonexistent/b.ttf"])
        self.assertIn("/nonexistent/a.ttf", str(caught.exception))

    @unittest.skipUnless(HAS_PILLOW, "Pillow not installed")
    def test_shipped_font_candidates_resolve(self):
        wallpaper.resolve_font_path("cjk")
        wallpaper.resolve_font_path("mono")


class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.entries = wallpaper.load_skills()
        self.rects = wallpaper.layout(wallpaper.CANVAS, self.entries)

    def test_one_rect_per_entry(self):
        self.assertEqual(len(self.rects), len(self.entries))

    def test_rects_share_size(self):
        self.assertEqual({rect.w for rect in self.rects}, {self.rects[0].w})
        self.assertEqual({rect.h for rect in self.rects}, {self.rects[0].h})

    def test_rects_stay_inside_canvas(self):
        width, height = wallpaper.CANVAS
        for rect in self.rects:
            self.assertGreaterEqual(rect.x, 0)
            self.assertGreaterEqual(rect.y, 0)
            self.assertLessEqual(rect.x + rect.w, width)
            self.assertLessEqual(rect.y + rect.h, height)

    def test_rects_do_not_overlap(self):
        for i, a in enumerate(self.rects):
            for b in self.rects[i + 1:]:
                separated = (
                    a.x + a.w <= b.x or b.x + b.w <= a.x or a.y + a.h <= b.y or b.y + b.h <= a.y
                )
                self.assertTrue(separated, f"{a} overlaps {b}")

    def test_rects_leave_the_desktop_icon_column_free(self):
        for rect in self.rects:
            self.assertGreaterEqual(rect.x, wallpaper.ICON_SAFE_LEFT)

    def test_grid_divides_the_canvas_so_it_tiles(self):
        width, height = wallpaper.CANVAS
        self.assertEqual(width % wallpaper.GRID_MAJOR, 0)
        self.assertEqual(height % wallpaper.GRID_MAJOR, 0)
        self.assertEqual(wallpaper.GRID_MAJOR % wallpaper.GRID_MINOR, 0)


@unittest.skipUnless(HAS_PILLOW, "Pillow not installed")
class RenderTests(unittest.TestCase):
    def test_grid_matches_requested_size(self):
        self.assertEqual(wallpaper.blueprint_grid((800, 450)).size, (800, 450))

    def test_render_writes_a_png(self):
        with tempfile.TemporaryDirectory() as workspace:
            out_path = Path(workspace) / "wallpaper.png"
            image = wallpaper.render(wallpaper.load_skills(), (800, 450), out_path)
            self.assertEqual(image.size, (800, 450))
            self.assertTrue(out_path.is_file())
            self.assertGreater(out_path.stat().st_size, 0)

    def test_render_is_deterministic_without_stamp(self):
        entries = wallpaper.load_skills()
        self.assertEqual(
            wallpaper.render(entries, (800, 450)).tobytes(),
            wallpaper.render(entries, (800, 450)).tobytes(),
        )


if __name__ == "__main__":
    unittest.main()
