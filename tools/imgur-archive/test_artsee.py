import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app


URL = "https://artsee.cc/collection/182-the-art-of-star-wars-the-mandalorian"
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8"
    "/x8AAwMCAO+a0X8AAAAASUVORK5CYII="
)


class ArtseeImportTests(unittest.TestCase):
    def setUp(self):
        workspace = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = workspace / "input"
        self.root = workspace / "output"
        self.source.mkdir()
        self.root.mkdir()
        fetch = self.enterContext(patch.object(app, "fetch"))
        fetch.return_value = ("<title>曼达洛人 - ArtSee</title>".encode(), "text/html")

    def add_page(self, name):
        (self.source / name).write_bytes(PNG)

    def test_preserves_gaps_and_imports_only_missing_pages(self):
        self.add_page("page-1.png")
        self.add_page("page-3.png")
        folder, counts = app.import_artsee(URL, self.source, self.root)
        self.assertEqual(folder.name, "曼达洛人")
        self.assertEqual(counts["saved"], 2)
        self.assertEqual(sorted(p.name for p in folder.glob("*.png")), ["001.png", "003.png"])

        self.add_page("page-2.png")
        same_folder, counts = app.import_artsee(URL, self.source, self.root)
        self.assertEqual(same_folder, folder)
        self.assertEqual((counts["saved"], counts["existing"]), (1, 2))
        self.assertEqual((folder / "002.png").read_bytes(), PNG)
        manifest = (folder / "来源.md").read_text(encoding="utf-8")
        self.assertIn(URL, manifest)
        self.assertLess(manifest.index("002.png"), manifest.index("003.png"))
        _, counts = app.import_artsee(URL, self.source, self.root)
        self.assertEqual((counts["saved"], counts["existing"]), (0, 3))

    def test_rejects_unclear_and_duplicate_page_numbers_before_import(self):
        for name in ("page-1.png", "001.png", "cover.png"):
            self.add_page(name)
        with self.assertRaisesRegex(ValueError, "(?s)无法识别页码.*第 1 页重复"):
            app.import_artsee(URL, self.source, self.root)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_existing_page_conflict_does_not_overwrite_or_add_other_pages(self):
        self.add_page("page-1.png")
        folder, _ = app.import_artsee(URL, self.source, self.root)
        self.add_page("page-2.png")
        (self.source / "page-1.png").write_bytes(PNG[:-12] + b"different" + PNG[-12:])
        with self.assertRaisesRegex(ValueError, "第 1 页与已归档图片不同"):
            app.import_artsee(URL, self.source, self.root)
        self.assertEqual((folder / "001.png").read_bytes(), PNG)
        self.assertFalse((folder / "002.png").exists())
