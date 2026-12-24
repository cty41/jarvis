"""Run from the dev environment with the PDF group's Python as argv[1]."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import pymupdf
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[3]
PDF = Path(sys.argv.pop(1)).resolve()
FIX = Path(__file__).parent / "fixtures"
OUT = Path(tempfile.mkdtemp(prefix="jarvis-parity-"))
print("PDF comparison:", OUT, flush=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)).encode()


def run(cmd, data, cwd):
    return subprocess.run(cmd, input=data, cwd=cwd, capture_output=True, timeout=100)


def pixels(page):
    pix = page.get_pixmap(dpi=96)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def check_ink(left, right):
    def coverage(im):
        gray = im.convert("L")
        low, high = gray.getextrema()
        if high-low < 85:
            raise AssertionError("Invisible syntax token")
        return gray.point(lambda v: round(255*(high-v)/(high-low)))
    if ImageChops.difference(coverage(left), coverage(right)).getextrema()[1] > 12:
        raise AssertionError("Changed glyph coverage")


def compare(a, b, name):
    with pymupdf.open(a) as old, pymupdf.open(b) as new:
        if len(old) != len(new):
            raise AssertionError(f"{name}: page count {len(old)} vs {len(new)}")
        for i, (x, y) in enumerate(zip(old, new)):
            with (OUT / "pages.jsonl").open("a", encoding="utf8") as log:
                log.write(json.dumps(dict(case=name, page=i+1, size=list(x.rect),
                    text=[digest(p.get_text().encode()) for p in (x,y)],
                    pixels=[digest(p.get_pixmap(dpi=96).samples) for p in (x,y)]))+"\n")
            if x.rect != y.rect:
                raise AssertionError(f"{name}: page {i+1} size")
            left, right = pixels(x), pixels(y)
            delta = ImageChops.difference(left, right)
            box = delta.getbbox()
            if name == "booklet":
                right.resize((390, round(390*right.height/right.width))).save(OUT/f"preview-{i+1}.png")
            if box:
                both = Image.new("RGB", (left.width * 2, left.height))
                both.paste(left)
                both.paste(right, (left.width, 0))
                both.save(OUT / f"{name}-{i+1}-pair.png")
                for kind, img in (("old", left), ("new", right), ("diff", delta)):
                    img.save(OUT / f"{name}-{i+1}-{kind}.png")
            if box and name == "highlight":
                # Only the foreground colors of this single synthetic code line may differ.
                words = x.get_text("words")
                if [word[4] for word in words] != ["value", "=", "42"]:
                    raise AssertionError("Unexpected syntax fixture")
                for word, other in zip(words, y.get_text("words"), strict=True):
                    # Separate colored runs round the operator origin by 0.0083 pt on Windows.
                    x0, y0, x1, y1, token, *_ = word
                    if (word[4:] != other[4:] or y0 != other[1] or y1 != other[3] or
                            any(abs(word[k]-other[k]) > (0.01 if token == "=" else 0) for k in (0, 2))):
                        raise AssertionError("Syntax highlighting changed code positions")
                    if token == "value":
                        continue
                    region = (int(x0*4/3), int(y0*4/3), int(x1*4/3)+1, int(y1*4/3)+1)
                    check_ink(left.crop(region), right.crop(region))
                    delta.paste((0,0,0), region)
                box = delta.getbbox()
            def links(p):
                return [(v.get("uri"), v.get("page"), v.get("to")) for v in p.get_links()]
            if x.get_text() != y.get_text() or links(x) != links(y) or box:
                raise AssertionError(f"{name}: page {i+1} text/link/pixels differ, box={box}")


class Parity(unittest.TestCase):
    def test_dual_export(self):
        data = encoded("# 合成报告 / Example\n\n| Item | Value |\n|---|---|\n| Growth | 10% |\n\n[Reference](https://example.org)")
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            old, new = folder / "old.pdf", folder / "new.md"
            (folder / "new.pdf").write_bytes(b"prior")
            for skill, target, flags in (("answer-to-pdf", old, []), ("answer-export", new, ["--format", "both"])):
                result = run([PDF, "-B", "-X", "utf8", ROOT / skill / "scripts/export.py", "--out", target, *flags], data, folder)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((folder / "new.pdf").read_bytes(), b"prior")
            self.assertFalse(new.exists())
            new = folder / "new (1).md"
            self.assertEqual(new.read_bytes(), data)
            compare(old, new.with_suffix(".pdf"), "dual-export")

    @classmethod
    def setUpClass(cls):
        cls.old = OUT / "legacy"
        for rel, sha in json.loads((FIX / "legacy.json").read_bytes()).items():
            data = (ROOT / rel).read_bytes()
            if digest(data.replace(b"\r\n", b"\n")) != sha:
                raise AssertionError(f"Legacy baseline 7354bc5 changed: {rel}")
            target = cls.old / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        modules = Path("tools/pdf-render/node_modules")
        npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
        if not npm:
            raise RuntimeError("npm required for isolated legacy verification")
        prefix = cls.old / modules.parent
        subprocess.run([npm, "ci", "--ignore-scripts", "--prefer-offline", "--no-audit", "--no-fund"],
                       cwd=prefix, check=True, timeout=240)
        tree = subprocess.check_output([npm, "ls", "--all", "--json"], cwd=prefix)
        (OUT / "dependencies.json").write_bytes(tree)
        lock = json.loads((prefix / "package-lock.json").read_bytes())
        for rel, entry in lock["packages"].items():
            if rel and not entry.get("optional"):
                actual = json.loads((prefix / rel / "package.json").read_bytes())
                if actual["version"] != entry["version"]:
                    raise AssertionError(f"Dependency drift: {rel}")
        cls.addClassCleanup(shutil.rmtree, cls.old / modules)
        cls.js = cls.old / "answer-to-pdf/scripts"
        cls.py = ROOT / "answer-to-pdf/scripts/export.py"
        browser = subprocess.check_output([PDF, "-B", "-c",
            "from render import *\nwith sync_playwright() as p: print(locate(p.chromium) or p.chromium.executable_path)"],
            cwd=ROOT / "tools/pdf-render", encoding="utf8").strip()
        os.environ["JARVIS_CHROMIUM"] = browser
        (OUT / "browser.txt").write_text(browser + "\n" + digest(Path(browser).read_bytes()), encoding="utf8")

    def pair(self, name, source, *args, edition=False, failure=False, must=None):
        data = encoded(source)
        paths = []
        for side in ("old", "new", "runner"):
            folder = OUT / name / side
            folder.mkdir(parents=True)
            target = folder / "回归 output.pdf"
            if side == "old":
                cmd = (["node", self.js / "edition.mjs", target] if edition else
                       ["node", self.js / "export.mjs", "--out", target, *args])
            else:
                cmd = [PDF, "-B", self.py, "--out", target, *(["--edition"] if edition else args)]
            if side == "runner":
                shell = shutil.which("pwsh")
                self.assertTrue(shell)
                cmd = [shell, "-NoProfile", "-File", ROOT / "scripts/run.ps1", "pdf",
                       "answer-to-pdf/scripts/export.py", *cmd[3:]]
                proc = subprocess.run(cmd, input=data, cwd=folder, capture_output=True, timeout=100,
                                      env={**os.environ, "PATH": str(Path(shell).parent)})
            elif side == "new":
                # Use Python's bundled browser driver without any system Node/npm.
                proc = subprocess.run(cmd, input=data, cwd=folder, capture_output=True, timeout=100,
                                      env={**os.environ, "PATH": ""})
            else:
                proc = run(cmd, data, folder)
            with (OUT / "results.jsonl").open("a", encoding="utf8") as stream:
                stream.write(json.dumps(dict(case=name, side=side, args=list(map(str,cmd)), sha256=digest(data), code=proc.returncode,
                                             output=proc.stdout.decode(), error=proc.stderr.decode(errors="replace"))) + "\n")
            if failure:
                self.assertNotEqual(proc.returncode, 0)
                errors = {"bad-section": "第 2 节|Section 2", "tall": "第 2 节|Section 2", "invalid": "缺少标题|Missing title", "partial": "完整回答|complete answer",
                          "wrong": "ID 不匹配|Thread mismatch", "denied": "缺少授权图片|Missing authorized image",
                          "small": "小于 9 磅|below 9 pt"}
                self.assertRegex(proc.stderr.decode(), errors[name])
                self.assertEqual(list(folder.iterdir()), [])
                continue
            self.assertEqual(proc.returncode, 0, proc.stderr[:500])
            with pymupdf.open(target) as doc:
                if must:
                    self.assertIn(must, "".join(p.get_text() for p in doc))
            paths.append(target)
        if not failure:
            compare(paths[0], paths[1], name)
            compare(paths[1], paths[2], name+"-runner")
        return paths

    def test_amount(self):
        paths = self.pair("amount", "USD $100-$200 and $10/$20\n\n单价$10，合计$20。\n\n$1,000–$2,000\n\n$x^2$", must="$100-$200")

        self.pair("mixed", "$100-$200，公式为$x^2$。\n\n价格$10，合计$20。公式$x$\n\n"
                  "$1,000–$2,000，利润率$r$\n\n$10/$20，比例$p$\n\n$100-$200（$x$）\n\n"
                  r"$x$ and \$10, " + chr(96)+"$10/$20"+chr(96), must="$100-$200")
        self.mutation(paths[0], "currency", "$")
        self.pair("numeric", r"$2\pi$，再算$x$" + "\n\n$2(x+1)$，再算$x$\n\n"
                  "$2.5$，再算$x$\n\n$2.5$ and $x$\n\n$100-$200，公式$x$，成本$2.5$。")
        self.pair("table-math", "|正文|值|\n|---|---|\n" +
                  "|单价$10，合计$20。公式$x$|$2.5$，再算$x$|\n"*50 +
                  "\n" + r"\$10 " + chr(96)+"$20"+chr(96)+" note[^1]\n\n[^1]: end")

    def test_spaced_numeric_math(self):
        self.pair("spaced-numeric", "$2 + 3$，再算 $x$\n\n$2 + 3$，再算 $x^2$\n\n"
                  "$2 + 3$ and $x$\n\n单价 $20，公式$x$，再算 $2.5 - 1$，结果 $x^2$。\n\n"
                  r"$100 \times 5\%$，因此 $y=5$。", must="$20")

    def test_manuscript(self):
        tail = ("正文保持不变。Formula $x$ and [link](https://example.org).\n\n"*32)
        self.assertGreater(len(tail), 500)
        original = "First intro\n\n" + tail
        paths = self.pair("manuscript", original, must="First intro")
        self.mutation(paths[0], "word", "First")
        self.mutation(paths[0], "link")
        edited = original.replace("First intro", "Edited intro", 1)
        self.assertEqual(encoded(edited.split("\n\n",1)[1]), encoded(tail))
        intro = self.pair("intro", dict(mode="deep",layout="report",sections=[
            dict(id="one",body=edited)]), edition=True, must="Edited intro")
        for before, after in zip(paths, intro, strict=True):
            def remainder(path):
                with pymupdf.open(path) as pdf:
                    content = "".join(p.get_text() for p in pdf)
                    self.assertEqual(content.count("正文保持不变"), 32)
                    return content.split("intro", 1)[1]
            self.assertEqual(remainder(before), remainder(after))
        self.pair("expanded", dict(mode="deep", layout="report", sections=[
            dict(id="one",body=edited+"Further discussion.")]), edition=True, must="Further discussion.")

    def mutation(self, original, case, needle=None):
        changed = OUT / (case+".pdf")
        with pymupdf.open(original) as doc:
            page = doc[0]
            if case == "link":
                link = next(l for l in page.get_links() if l.get("uri"))
                link["uri"] = "https://example.invalid/"
                page.update_link(link)
            elif needle:
                page.add_redact_annot(page.search_for(needle)[0], text="Other" if case == "word" else "", fontsize=7)
                page.apply_redactions()
            else:
                page.draw_rect(page.get_image_info()[0]["bbox"], fill=(0,0,1))
            doc.save(changed)
        with self.assertRaisesRegex(AssertionError, "pixels differ"):
            compare(original, changed, "mutation-"+case)

    def test_images(self):
        mapping = {}
        for key, color in [("a/b","red"), ("a%2Fb","blue")]:
            path = OUT / (color + ".png")
            Image.new("RGB", (60,40), color).save(path)
            mapping[key] = str(path)
        file = OUT / "assets.json"
        file.write_bytes(encoded(mapping))
        paths = self.pair("images", "![A](a/b) ![B](a%2Fb)", "--assets", file)
        self.mutation(paths[0], "image")
        sections = [dict(id=str(i), body=f"![图](中文%20键) note[^1] again[^1]\n\n[^1]: source {i}", assets={"中文 键": v})
                    for i, v in enumerate(mapping.values())]
        self.pair("original", dict(mode="verbatim", layout="original", sections=sections), edition=True)

    def test_jsonl(self):
        rows = [{"type":"session_meta","payload":{"id":"ok"}}]
        for text in ("early\u2028text\u2029line\u0085tail", "final answer"):
            for kind in ("task_started","task_complete"):
                rows.append(dict(type="event_msg", payload=dict(type=kind,turn_id="a",last_agent_message=text)))
        file = OUT / "sample.jsonl"
        file.write_bytes(b"\r\n".join(map(encoded,rows)))
        self.pair("log", "", "--log", file, "--id", "ok", must="final answer")
        self.pair("log-turn", "", "--log", file, "--id", "ok", "--turn", "2", must="final answer")
        self.pair("first-turn", "", "--log", file, "--id", "ok", "--turn", "1", must="early")
        self.pair("wrong", "", "--log", file, "--id", "wrong", failure=True)

    def test_filename(self):
        code = chr(96)*3 + "python\nprint('hello')\n" + chr(96)*3
        for cmd, cwd in [
            (["node","--input-type=module","-e","import {filename} from './export.mjs';console.log(filename(process.argv[2]))",".",code], self.js),
            ([PDF,"-B","-c","import sys;from export import filename;print(filename(sys.argv[1]))",code], self.py.parent)]:
            self.assertEqual(subprocess.check_output(cmd,cwd=cwd).decode().strip(), "print('hello').pdf")

    def test_control(self):
        self.pair("messages", [dict(prompt="Q",text="verified"),dict(prompt="导出 PDF",text="[下载](x.pdf)")],
                  "--messages",must="verified")
        self.pair("partial", [dict(prompt="Q",text="partial",truncated=True)], "--messages", failure=True)
        self.pair("invalid", dict(mode="light",layout="booklet",sections=[]),edition=True,failure=True)
        self.pair("denied","![x](unmapped)",failure=True)

    def test_repeated(self):
        outputs = []
        for side in ["old","new","runner"]:
            folder = OUT/"repeat"/side
            folder.mkdir(parents=True)
            target = folder/"报告.pdf"
            target.write_bytes(b"prior")
            messages = [dict(prompt="same", text="selected body")]
            for index in range(1,4):
                cmd = ["node", self.js/"export.mjs"] if side=="old" else [PDF,"-B",self.py]
                if side == "runner":
                    cmd = [shutil.which("pwsh"), "-NoProfile", "-File", ROOT/"scripts/run.ps1",
                           "pdf", "answer-to-pdf/scripts/export.py"]
                proc = run([*cmd,"--messages","--out",target], encoded(messages), folder)
                self.assertEqual(proc.returncode,0,proc.stderr)
                result = folder/f"报告 ({index}).pdf"
                self.assertEqual(Path(proc.stdout.decode().strip()),result)
                with pymupdf.open(result) as doc:
                    self.assertIn("selected body",doc[0].get_text())
                messages.append(dict(prompt="导出 PDF",text=f"[下载 PDF]({result.name})"))
            self.assertEqual(target.read_bytes(), b"prior")
            outputs.append(result)
        compare(outputs[0], outputs[1], "repeat")
        compare(outputs[1], outputs[2], "repeat-runner")

    def test_delivery_contract(self):
        # Legacy status selection is defective. Record the old outcome and
        # require exact selection or refusal from both supported entry paths.
        folder = OUT / "中英 receipts"
        folder.mkdir()
        for i, (prompt, notice, refuse) in enumerate([
            ("Export PDF", "PDF is ready.", False),
            ("导出 PDF", "PDF 已生成。", False),
            ("Export PDF", "PDF export failed. [Download](report (1).pdf)", True),
            ("导出 PDF", "导出失败。", True),
        ]):
            messages = [dict(prompt="Q",text="source words"), dict(prompt=prompt,text=notice)]
            rows = [dict(type="session_meta", payload=dict(id="fixture"))]
            for j, item in enumerate(messages):
                rows.extend([dict(type="event_msg",payload=dict(type="task_started",turn_id=str(j))),
                             dict(type="response_item",payload=dict(type="message",role="user",
                                  content=[dict(type="input_text",text=item["prompt"])])),
                             dict(type="event_msg",payload=dict(type="task_complete",turn_id=str(j),
                                  last_agent_message=item["text"]))])
            log = folder / f"{i}.jsonl"
            log.write_bytes(b"\n".join(map(encoded,rows)))
            args = ["--log",log,"--id","fixture"] if i in (1,2) else ["--messages"]
            for side, cmd in [("old", ["node", self.js/"export.mjs"]), ("new",[PDF,"-B",self.py]),
                              ("runner",[shutil.which("pwsh"),"-NoProfile","-File",ROOT/"scripts/run.ps1",
                                         "pdf","answer-to-pdf/scripts/export.py"])]:
                path = folder / f"{side}-{i}.pdf"
                proc = run([*cmd,*args,"--out",path], encoded(messages), ROOT if side=="runner" else folder)
                with (OUT/"delivery.jsonl").open("a",encoding="utf8") as stream:
                    stream.write(json.dumps(dict(side=side,notice=notice,code=proc.returncode,
                        stderr=proc.stderr.decode(errors="replace"))) + "\n")
                if refuse and side != "old":
                    self.assertNotEqual(proc.returncode,0)
                    self.assertIn(b"delivery failed",proc.stderr)
                    self.assertFalse(path.exists())
                else:
                    self.assertEqual(proc.returncode,0,proc.stderr)
                    with pymupdf.open(path) as doc:
                        if side != "old":
                            self.assertEqual(doc[0].get_text().strip(),"source words")
            if not refuse:
                compare(folder/f"new-{i}.pdf",folder/f"runner-{i}.pdf",f"delivery-{i}")

    def test_highlight(self):
        ink = Image.new("RGB",(10,10),"white")
        ink.paste("black",(2,2,7,7))
        self.assertRaises(AssertionError, check_ink, ink, Image.new("RGB", ink.size, "white"))
        partial = ink.copy()
        partial.putpixel((4,4),(255,255,255))
        self.assertRaises(AssertionError, check_ink, ink, partial)
        self.pair("highlight", "~~~python\n  value = 42\n~~~", must="value = 42")

    def test_pages(self):
        source = "# 河谷札记 Test\n\n中文 mixed **重点** $x^2$\n\n"+("段落 paragraph 甲乙丙丁。\n\n"*45)
        source += "~~~mermaid\nflowchart LR\nA[第一阶段]-->B[第二阶段]-->C[第三阶段]-->D[第四阶段]-->E[第五阶段]\n~~~"
        self.pair("long", source)
        self.pair("booklet", dict(mode="light", layout="booklet", title="河谷札记", sections=[
            dict(id="a", title="雾", body="清晨 **雾**\n\n"+("This is a test. "*230)),
            dict(id="b", title="夜", body="夜色。")]), edition=True)
        table = "|序号|描述|\n|---|---|\n"+"".join(f"|{i}|跨页检查|\n" for i in range(80))
        self.pair("report", dict(mode="deep", layout="report", title="标题 <&>"*10, sections=[
            dict(id="a", title="表", body=table+"\n\n$10/$20，比例$p$\n\n**图注** [link](https://example.org) [^1]\n\n[^1]: first"),
            dict(id="b", title="代码", body="~~~\n  "+"long "*90+"\n~~~\n\ntext[^1]\n\n[^1]: second")]), edition=True)

    def test_grouped_charts(self):
        first = dict(id="one", title="长标题"*9, group="part", body="我有**一个**想法。\n\n"*36)
        second = dict(id="two", title="图", group="part", body="**题注**\n\n~~~mermaid\ngraph LR\nA-->B\n~~~")
        book = dict(mode="light", layout="booklet", title="分组", sections=[first,second])
        self.pair("grouped", book, edition=True, must="题注")
        second["body"] = "![private](unmapped)"
        self.pair("bad-section", book, edition=True, failure=True)
        second["body"] = "~~~mermaid\nflowchart TD\n" + "-->".join(f"N{i}" for i in range(24)) + "\n~~~"
        self.pair("tall", book, edition=True, failure=True)

    def test_diagrams(self):
        charts = ["flowchart TD\nA[中文]-->B","graph LR\nA-->B","sequenceDiagram\nA->>B: hello",
                  "mindmap\n  root\n    branch","gantt\n  Task :a, 2026-01-01, 2d","classDiagram\nA <|-- B",
                  "stateDiagram-v2\n[*] --> Active","erDiagram\nA ||--o{ B : has",'pie\n "Yes" : 42',"timeline\n 2020 : Event"]
        self.pair("charts", "\n\n".join("~~~mermaid\n"+src+"\n~~~" for src in charts))
        self.pair("small","~~~mermaid\nflowchart LR\n"+"-->".join(f"A{i}[第一阶段]" for i in range(9))+"\n~~~",failure=True)


if __name__ == "__main__":
    unittest.main()
