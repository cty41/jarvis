import json
import sys
import tempfile
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "answer-to-pdf/scripts"))
from export import codex_turns, select, filename, render
from render import compose, markup, diagram, locate, sync_playwright, encode


class Sources(unittest.TestCase):
    def test_probe_resumes_only_missing_browser(self):
        import runpy
        from unittest.mock import patch, MagicMock
        probe = str(ROOT / "tools/pdf-render/probe.py")
        with patch("assets.valid", return_value=True), patch("render.locate", return_value=None), \
             patch("render.sync_playwright") as pw, patch("subprocess.run") as install, \
             patch.object(sys, "argv", [probe]):
            launch = pw.return_value.__enter__.return_value.chromium.launch
            missing = RuntimeError("Executable doesn't exist")
            browser = MagicMock()
            session = browser.new_page.return_value.context.new_cdp_session.return_value
            session.send.return_value = {"root": {"nodeId": 1}, "nodeId": 2,
                                         "fonts": [{"glyphCount": 2, "familyName": "Test"}]}
            launch.side_effect = [missing, missing, browser]
            with self.assertRaises(SystemExit) as failed:
                runpy.run_path(probe)
            self.assertEqual(failed.exception.code, 21)
            install.assert_not_called()
            sys.argv.append("--install-browser")
            runpy.run_path(probe)
            install.assert_called_once()
            browser.close.assert_called_once()

    def test_cache_repair(self):
        import assets
        import shutil
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "cache"
            original = assets.CACHE
            with patch.object(assets, "CACHE", dest), patch.object(assets, "download",
                    side_effect=lambda stage: shutil.copytree(original, stage)) as download:
                for name in ("katex", "mermaid"):
                    (dest/name).mkdir(parents=True)
                    (dest/name/"ready").touch()
                self.assertFalse(assets.valid(dest))
                assets.prepare()
                assets.prepare()
                self.assertEqual(download.call_count, 1)
                for glob in ("*.js", "*.css", "*.woff2"):
                    file = next(dest.rglob(glob))
                    file.unlink()
                    self.assertFalse(assets.valid(dest))
                    assets.prepare()
                    file.write_bytes(b"damaged")
                    self.assertFalse(assets.valid(dest))
                    assets.prepare()
                    self.assertTrue(assets.valid(dest))
                lock = Path(tmp) / "lock"
                lock.write_bytes(assets.LOCK.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
                with patch.object(assets, "LOCK", lock):
                    self.assertTrue(assets.valid(dest))
                manifest = json.loads((assets.ROOT/"browser-assets.json").read_bytes())
                manifest["files"] = {}
                (Path(tmp)/"browser-assets.json").write_text(json.dumps(manifest))
                with patch.object(assets, "ROOT", Path(tmp)):
                    self.assertFalse(assets.valid(dest))
                lock.write_bytes(assets.LOCK.read_bytes()+b" ")
                with patch.object(assets, "LOCK", lock):
                    self.assertRaisesRegex(ValueError, "manifest mismatch", assets.prepare)
                self.assertTrue(assets.valid(dest))
                (dest/"mermaid"/"ready").unlink()
                download.side_effect = OSError("interrupted")
                self.assertRaises(OSError, assets.prepare)
                self.assertFalse(assets.valid(dest))
                self.assertTrue((dest/"katex"/"ready").exists())

    def test_select(self):
        records = [dict(type="session_meta", payload=dict(id="test"))]
        for source in (" first ", "second"):
            records.extend([dict(type="event_msg", payload=dict(type="task_started", turn_id="1")),
                            dict(type="response_item", payload=dict(type="message", role="user",
                                 content=[dict(type="input_text", text="repeat")])),
                            dict(type="event_msg", payload=dict(type="task_complete", turn_id="1", last_agent_message=source))])
        log = "\n".join(map(json.dumps, records))
        self.assertRaises(ValueError, codex_turns, log, "wrong")
        turns = codex_turns(log, "test")
        self.assertRaises(ValueError, select, turns, "repeat")
        self.assertEqual(select(turns, turn="1"), " first ")
        self.assertRaises(ValueError, select, [dict(text="partial", truncated=True)])
        self.assertEqual(select(turns + [dict(text="[下载](x.pdf)")]), "second")
        self.assertEqual(select(turns + [dict(text="PDF analysis")]), "PDF analysis")
        self.assertEqual(filename("# 中文\n正文"), "中文.pdf")
        self.assertEqual(filename("text", "CON"), "_CON.pdf")

    def test_boundaries(self):
        for value in ["$100-$200", "$1,000–$2,000", "单价$10，合计$20。", "$10/$20", "$10 and $20"]:
            self.assertIn(value, markup(value, {}, None, []))
        for value in ["$100-$200，公式为$x^2$。", "价格$10，合计$20。公式$x$"]:
            from unittest.mock import Mock
            page = Mock()
            page.evaluate.return_value = "FORMULA"
            self.assertIn(value[:value.index("$x")]+'<span class="math inline">FORMULA', markup(value, {}, page, []))
        for separator in ["\n", "\r\n"]:
            body = "a\u2028b\u2029c\u0085d"
            rows = [dict(type="session_meta", payload=dict(id="t")),
                    dict(type="event_msg", payload=dict(type="task_started", turn_id="1")),
                    dict(type="response_item", payload=dict(type="message", role="user",
                         content=[dict(type="input_text", text=body)])),
                    dict(type="event_msg", payload=dict(type="task_complete", turn_id="1", last_agent_message=body)),
                    dict(type="event_msg", payload=dict(type="task_started", turn_id="2"))]
            log = separator.join(json.dumps(r, ensure_ascii=False) for r in rows)
            self.assertEqual(codex_turns(log, "t"), [dict(id="1", prompt=body+"\n", text=body)])
            for bad in ["{", '{"type":"event_msg","payload":{"type":"thread_rolled_back"}}']:
                self.assertRaises(ValueError, codex_turns, log+separator+bad, "t")

    def test_numeric_formula(self):
        class Recorder:
            def evaluate(self, script, args=None):
                if args is None:
                    return True
                calls.append(args[0])
                return "formula"
        for expr in (r"2\pi", "2(x+1)", "2.5", "1,000", "2+3", "-2",
                     "2 + 3", "2.5 - 1", r"100 \times 5\%"):
            for sep in ("，再算", " and "):
                calls = []
                markup(f"\u0024{expr}\u0024{sep}$x$", {}, Recorder(), [])
                self.assertEqual(calls, [expr, "x"], (expr, sep))
        calls = []
        markup("单价 $20，公式$x$，再算 $2 + 3$，结果 $x^2$。", {}, Recorder(), [])
        self.assertEqual(calls, ["x", "2 + 3", "x^2"])
        calls = []
        markup(r"单价 $20 USD，公式$\pi$", {}, Recorder(), [])
        self.assertEqual(calls, [r"\pi"])

    def test_status_only(self):
        for prompt in ("Export PDF", "导出 PDF"):
            first = dict(prompt="Q", text="body")
            for msg in ("PDF is ready.", "已生成 PDF。", "PDF 已生成。", "[View PDF](a.pdf)"):
                self.assertEqual(select([first, dict(prompt=prompt, text=msg)]), "body")
            for msg in ("PDF export failed.", "导出失败。", "生成 PDF 失败。", "Failed to export PDF. [file](x.pdf)"):
                last = dict(prompt=prompt, text=msg)
                self.assertRaisesRegex(ValueError, "failed", select, [first, last])
                self.assertEqual(select([first, last], turn="2"), msg)
            analysis = "PDF export failed. Here is why."
            self.assertEqual(select([first, dict(prompt=prompt, text=analysis)]), analysis)

    def test_delivery(self):
        turns = [dict(prompt="topic", text=" exact body ")]
        for msg in ["PDF exported successfully. [file](x.pdf)", "Your PDF is ready: [Download PDF](a.pdf)"]:
            turns.append(dict(prompt="Export a PDF", text=msg))
            self.assertEqual(select(turns), " exact body ")
        self.assertEqual(select(turns, turn="2"), turns[1]["text"])
        self.assertEqual(select(turns, match="topic"), " exact body ")
        self.assertRaises(ValueError, select, turns, match="Export")
        last = dict(prompt="Export a PDF", text="[report](x.pdf)")
        self.assertRaisesRegex(ValueError, "Ambiguous", select, turns+[last])
        for prompt, body in [("source", "[report](x.pdf)"), ("Export a PDF", "PDF is ready. [x](x.pdf) Costs rose.")]:
            self.assertEqual(select(turns+[dict(prompt=prompt,text=body)]), body)
        multi = "[download](x.pdf) analysis [source](y.pdf)"
        self.assertEqual(select(turns+[dict(prompt="导出 PDF", text=multi)]), multi)
        for prompt in ("导出 PDF", "Export a PDF"):
            for link in ("[下载 PDF](D:/目录 (a)/report (1).pdf)", "[Download PDF](a%281%29.pdf?q=1)"):
                self.assertEqual(select(turns+[dict(prompt=prompt,text=link)]), " exact body ")
            self.assertRaisesRegex(ValueError, "Ambiguous", select, turns+[dict(prompt=prompt,text="[report](x.pdf)")])
            for status in ["Successfully exported PDF.", "PDF saved.", "已导出 PDF。"]:
                self.assertEqual(select(turns+[dict(prompt=prompt,text=status+" [file](x.pdf)")]), " exact body ")
        for fence in ["~~~", chr(96)*3]:
            self.assertEqual(filename(fence+"python\nhello()\n"+fence), "hello().pdf")
        self.assertEqual(filename("# A\n# B", "chosen"), "chosen.pdf")
        self.assertEqual(filename("body", "NUL.txt"), "_NUL.txt.pdf")
        self.assertEqual(filename("a"*50), "a"*30+".pdf")

    def test_markup(self):
        for src in ["", "::widget{}", "![x](../x)", "![x](https://example.org)"]:
            self.assertRaises(ValueError, markup, src, {}, None, [])
        html = markup("<script>\n\n[link](D:/test)\n\n- [x] test\n\n> [!NOTE]\n> abc\n\nhi[^1]\n\n[^1]: ok\n\n~~~python\npass\n~~~", {}, None, [])
        for word in ["☑", "alert NOTE", "footnote-ref", "&lt;script&gt;", 'class="k"']:
            self.assertIn(word, html)
        self.assertNotIn('href="D:', html)

    def test_sections(self):
        doc = dict(mode="verbatim", layout="original", sections=[dict(id="a", body="first"), dict(id="b", body="second")])
        html = compose(doc, None, [])
        self.assertLess(html.index("first"), html.index("second"))
        self.assertNotIn("<h2>", html)
        doc["sections"][1]["id"] = "a"
        self.assertRaises(ValueError, compose, doc, None, [])
        with tempfile.TemporaryDirectory() as tmp:
            doc = dict(mode="light", layout="booklet", title="<book>", sections=[])
            for key in ("one", "two"):
                file = Path(tmp) / (key + ".png")
                file.write_bytes(key.encode())
                doc["sections"].append(dict(id=key, title=key, group="g", body="![x](a) hi[^1]\n\n[^1]: text", assets={"a": str(file)}))
            html = compose(doc, None, [])
            for word in ["&lt;book&gt;", "grouped", "1-fn", "2-fn", encode(b"one"), encode(b"two")]:
                self.assertIn(word, html)

    def test_image_and_math(self):
        import base64
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "image.png"
            path.write_bytes(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="))
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=locate(pw.chromium))
                page = browser.new_page(offline=True)
                html = markup(r"\(x^2\) \[y^2\] $z$ ![中文](key)", {"key":str(path)}, page, [])
                self.assertEqual(html.count('class="katex"'), 3)
                self.assertIn("data:image/png", html)
                browser.close()
            target = Path(tmp) / "mixed.pdf"
            render("![中文](key)\n\n$x^2$", target, {"key":str(path)})
            self.assertTrue(target.read_bytes().startswith(b"%PDF"))

    def test_charts(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=locate(pw.chromium))
            page = browser.new_page(offline=True, viewport={"width":760, "height":800})
            for i, src in enumerate(["flowchart TD\nA[中文]-->B","graph LR\nA-->B","sequenceDiagram\nA->>B: hello",
                    "mindmap\n  root\n    branch","gantt\n  Task :a, 2026-01-01, 2d","classDiagram\nA <|-- B",
                    "stateDiagram-v2\n[*] --> Active","erDiagram\nA ||--o{ B : has",'pie\n "Yes" : 42',"timeline\n 2020 : Event"]):
                with self.subTest(source=src):
                    self.assertTrue(diagram(page,src,i)["url"].startswith("data:image/svg+xml"))
            self.assertRaises(ValueError, diagram, page, "click A", 10)
            self.assertRaises(ValueError, diagram, page, "flowchart LR\n"+"-->".join(f"A{i}[第一阶段]" for i in range(9)), 11)
            browser.close()

    def test_caption_and_tall_chart(self):
        from render import ROOT as renderer, EDITION, read
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=locate(pw.chromium))
            try:
                page = browser.new_page(offline=True, java_script_enabled=False)
                doc = dict(mode="light", layout="booklet", title="书", sections=[
                    dict(id=str(i), title=str(i), body=body) for i, body in enumerate([
                        "我有**一个**想法。\n\n正文。", "**题注**", "~~~mermaid\ngraph TD\nA-->B\n~~~"])])
                engine = browser.new_page(offline=True)
                css = read(renderer / "print.css") + read(EDITION)
                page.set_content(f'<style>{css}</style><body class="booklet">{compose(doc,engine,[])}</body>')
                prepare = "(" + read(renderer / "prepare.js") + ")"
                page.evaluate(prepare, [])
                sizes = page.eval_on_selector_all("article p", "ps=>ps.map(p=>parseFloat(getComputedStyle(p).fontSize))")
                self.assertEqual(sizes[0], sizes[1])
                self.assertLess(sizes[2], sizes[1])
                svg = b'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="950"></svg>'
                chart = dict(width=100, url="data:image/svg+xml;base64,"+encode(svg))
                self.assertRaisesRegex(Exception, "Chart too large in section 3", page.evaluate, prepare, [chart])
            finally:
                browser.close()

    def test_booklet(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "测试.pdf"
            path.write_bytes(b"prior")
            doc = dict(mode="light",layout="booklet",title="书",sections=[
                dict(id="a",title="甲",body="一段 **重点**\n\n"*45),
                dict(id="b",title="乙",body="|a|b|\n|---|---|\n|1|2|\n\n$x^2$\n\n~~~mermaid\ngraph LR\nA-->B\n~~~")])
            actual = Path(render(doc,path))
            self.assertTrue(actual.read_bytes().startswith(b"%PDF-"))
            self.assertEqual(path.read_bytes(), b"prior")
            doc["sections"][1]["body"]="~~~mermaid\nclick A\n~~~"
            self.assertRaisesRegex(ValueError, "Section 2", render, doc, path)
            self.assertEqual(len(list(Path(tmp).iterdir())), 2)


if __name__ == "__main__":
    unittest.main()
