"""Black-box checks without site packages or browser tools."""
from pathlib import Path
import json
import runpy
import subprocess
import sys
import tempfile
import unittest

ENTRY = Path(__file__).resolve().parents[1] / "scripts/export.py"


class ExportTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.dest = self.root / "中文.md"

    def call(self, data, *args, ok=True):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", ENTRY, "--out", self.dest, *args],
                                cwd=self.root, input=data, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result

    def test_lossless_collision(self):
        data = b"\xef\xbb\xbf# T\r\n\r\n|a|\n|---|\n~~~\nx\n~~~\n[^1]: test"
        self.call(data)
        self.call(b"new")
        self.assertEqual(self.dest.read_bytes(), data)
        self.assertEqual((self.root / "中文 (1).md").read_bytes(), b"new")

    def test_receipts_and_selection(self):
        items = [{"prompt": "same", "text": value} for value in
                 ("First", "Final", "[Download MD](a.md) [Download PDF](b.pdf)", "[下载 MD](c.md)")]
        data = json.dumps(items).encode()
        self.call(data, "--messages", "--match", "same", ok=False)
        self.call(data, "--messages")
        self.assertEqual(self.dest.read_bytes(), b"Final")
        self.call(data, "--messages", "--turn", "1")
        self.assertEqual((self.root / "中文 (1).md").read_bytes(), b"First")

    def test_delivery_boundaries(self):
        items = [{"prompt": "export", "text": "Analysis [Download MD](a.md)"},
                 {"prompt": "export", "text": "Saved MD: [Download MD](a.md)"}]
        self.call(json.dumps(items).encode(), "--messages")
        self.assertEqual(self.dest.read_bytes(), b"Analysis [Download MD](a.md)")
        items[-1]["text"] = "Export failed"
        self.call(json.dumps(items).encode(), "--messages", ok=False)

    def test_invalid_sources(self):
        for raw in (b"", b"\xff", b"\x00"):
            self.call(raw, ok=False)
        self.call(b'[{"truncated":true,"text":"cut"}]', "--messages", ok=False)
        self.call(b'[{"text":"[Download MD](a.md)"}]', "--messages", ok=False)
        self.assertFalse(self.dest.exists())

    def test_plain_and_missing_directory(self):
        self.call(b"~~~\n# x\n<a>", "--plain")
        self.assertEqual(self.dest.read_bytes(), b"~~~~\n~~~\n# x\n<a>\n~~~~\n")
        self.dest = self.root / "missing" / "file.md"
        self.call(b"x", ok=False)
        self.assertFalse(self.dest.exists())

    def test_shared_receipts(self):
        select = runpy.run_path(str(ENTRY))["legacy"]["select"]
        turns = [{"prompt": "Q", "text": "original"}]
        for prompt, notice in [
            ("保存为 Markdown", "已保存 Markdown"),
            ("", "已保存 Markdown"),
            ("导出两个版本", "[下载 MD](a.md) [下载 PDF](a.pdf)"),
            ("Save both", "Saved Markdown. [Download MD](a (1).md)"),
            ("导出 MD", "已导出 Markdown。[下载 MD](a.md)"),
        ]:
            turns.append(dict(prompt=prompt, text=notice))
            self.assertEqual(select(turns), "original")
            self.assertEqual(select(turns, turn=str(len(turns))), notice)
        self.call(json.dumps(turns).encode(), "--messages")
        self.assertEqual(self.dest.read_bytes(), b"original")
        for text in ("[下载 MD](a.md)\n\nPDF 生成失败。", "Markdown saved; PDF export failed.",
                     "MD 导出失败。", "[report](report.md)", "已保存 Markdown，PDF 生成失败。"):
            cases = turns + [dict(prompt="导出两个版本", text=text)]
            self.assertRaises(ValueError, select, cases)
            self.call(json.dumps(cases).encode(), "--messages", ok=False)
        for text in ("PDF 生成失败。原因是缺少字体。", "Costs rose. [Download MD](a.md)"):
            self.assertEqual(select(turns + [dict(prompt="export", text=text)]), text)

    def test_pair_collisions(self):
        import concurrent.futures
        export = runpy.run_path(str(ENTRY))
        pdf = self.dest.with_suffix(".pdf")
        pdf.write_bytes(b"existing")
        (self.root / "中文 (1).md").write_bytes(b"other")
        def publish(n):
            data = str(n).encode()
            return export["publish_pair"](self.dest, data, data)
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            pairs = list(pool.map(publish, range(6)))
        self.assertEqual(len(set(pairs)), 6)
        for i, (md, doc) in enumerate(pairs):
            self.assertEqual(md.stem, doc.stem)
            self.assertEqual(md.read_bytes(), str(i).encode())
            self.assertEqual(doc.read_bytes(), md.read_bytes())
        self.assertEqual(pdf.read_bytes(), b"existing")
        self.assertFalse(self.dest.exists())
        self.assertFalse((self.root / "中文 (1).pdf").exists())

    def test_pdf_failure(self):
        result = self.call(b"text", "--format", "both", ok=False)
        self.assertIn(b"Partial export", result.stderr)
        self.assertEqual(self.dest.read_bytes(), b"text")
        self.dest = self.root / "only.pdf"
        self.call(b"text", "--format", "pdf", ok=False)
        self.assertEqual(len(list(self.root.iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
