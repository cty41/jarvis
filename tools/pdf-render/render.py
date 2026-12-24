"""Offline Markdown and edition printing. No ambient access to document paths."""
import base64
from html import escape
import os
from pathlib import Path
import re
from urllib.parse import unquote

from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from mdit_py_plugins.footnote import footnote_plugin
from playwright.sync_api import sync_playwright
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

from assets import CACHE, ROOT

KATEX = CACHE / "katex/dist"
EDITION = ROOT.parents[1] / "answer-to-pdf/references/edition.css"
CSP = """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:">"""
FORMAT = HtmlFormatter(nowrap=True)


def read(path):
    return path.read_text(encoding="utf-8")


def locate(engine):
    paths = [engine.executable_path, "/usr/bin/chromium", "/usr/bin/google-chrome",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    for key in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        if os.getenv(key):
            paths.extend(str(Path(os.environ[key]) / leaf) for leaf in
                         ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"))
    return os.getenv("JARVIS_CHROMIUM") or next((p for p in paths if Path(p).is_file()), None)


def encode(data):
    return base64.b64encode(data).decode("ascii")


def highlight_code(code, language, *_):
    try:
        return highlight(code, get_lexer_by_name(language, stripnl=False, ensurenl=False), FORMAT) if language else ""
    except ClassNotFound:
        return ""


def diagram(page, source, number):
    if re.search(r"^\s*---|%%\s*\{|^\s*(click|linkStyle\s+.*url\()", source, re.I | re.M):
        raise ValueError("Chart configuration and interaction disabled")
    if not page.evaluate("!!window.mermaid"):
        page.add_script_tag(path=str(CACHE / "mermaid/dist/mermaid.min.js"))
    job = read(ROOT / "chart.js")
    data = page.evaluate("args=>Promise.race([(" + job + ")(args),new Promise((_,reject)=>"
                         "setTimeout(()=>reject(Error('Chart timeout')),15000))])",
                         {"block": source, "index": number})
    w, h, font = (data[k] for k in ("w", "h", "font"))

    def scale(x, y):
        return min(max(1, 12.1 / font), x * 96 / 25.4 / w, y * 96 / 25.4 / h)

    wide = scale(174, 254) * font < 12
    ratio = scale(260, 168) if wide else scale(174, 254)
    if ratio * font < 12:
        raise ValueError("Chart below 9 pt on A4")
    return dict(wide=wide, width=w * ratio, url="data:image/svg+xml;base64," + encode(data["data"].encode()))


def markup(source, assets, page, images):
    if not isinstance(source, str) or not source.strip() or re.search(r"[\uE200-\uE202]|^::[a-z][\w-]*\{", source, re.M):
        raise ValueError("Empty or unsupported source")

    def formula(tex, opts):
        if not page.evaluate("!!window.katex"):
            page.add_script_tag(path=str(KATEX / "katex.min.js"))
        return page.evaluate("([tex,displayMode])=>katex.renderToString(tex,{displayMode,trust:false,throwOnError:true})",
                             [tex, opts["display_mode"]])

    md = MarkdownIt("commonmark", {"html": False, "breaks": True, "highlight": highlight_code})
    md.enable(["table", "strikethrough"]).use(footnote_plugin).use(
        dollarmath_plugin, renderer=formula, double_inline=True, allow_digits=False, allow_space=False, allow_labels=False)
    # A dollar starting a price must not consume the next formula opener.
    # Consume the whole number. Backtracking at a decimal point would
    # misclassify a closed expression such as $2.5$ as a price.
    price = re.compile(r"\$\d++(?:[,.]\d++)*+(?=[\s，。；：！？、（）\u3400-\u9fff]|[,.!?;:]|[-/–—](?=\$\d)|$)")

    def currency(state, silent):
        if state.src[state.pos] != "$":
            return False
        match = price.match(state.src, state.pos)
        if not match:
            return False
        end = state.src.find("$", match.end(), state.posMax)
        # A single closing delimiter still belongs to a numeric formula.
        # Only intervene when another dollar pair could be swallowed.
        if end < 0 or state.src.find("$", end + 1, state.posMax) < 0:
            return False
        # In "$2 + 3$，再算 $x$" the next dollar closes the expression.
        # Keep the legacy closing boundary for spaced numeric expressions,
        # but reserve TeX command openers in prices like "$20 USD，公式$\pi$".
        if (state.src[match.end()].isspace() and not state.src[end-1].isspace()
                and not re.match(r"[A-Za-z0-9_\\]", state.src[end+1])):
            return False
        if not re.match(r"\$[^\s$][^$\n]*\$", state.src[end:state.posMax]):
            return False
        if not silent:
            state.pending += match[0]
        state.pos = match.end()
        return True

    md.inline.ruler.before("math_inline", "currency", currency)
    # Recognize TeX delimiters before ordinary backslash escapes. Code spans
    # and fenced blocks are already consumed by Markdown and remain literal.
    def tex_delimiter(state, silent):
        start = state.pos
        opener = state.src[start:start + 2]
        if opener not in (r"\(", r"\["):
            return False
        closer = r"\)" if opener == r"\(" else r"\]"
        end = state.src.find(closer, start + 2, state.posMax)
        if end < 0:
            return False
        if not silent:
            token = state.push("tex_delimited", "", 0)
            token.content = state.src[start + 2:end]
            token.markup = opener
        state.pos = end + 2
        return True

    md.inline.ruler.before("escape", "tex_delimited", tex_delimiter)
    md.renderer.rules["tex_delimited"] = lambda ts, i, *_: formula(
        ts[i].content, {"display_mode": ts[i].markup == r"\["})
    normal_fence = md.renderer.rules["fence"]

    def fence(tokens, i, options, env):
        if tokens[i].info.strip().lower() != "mermaid":
            return normal_fence(tokens, i, options, env)
        index = len(images)
        try:
            images.append(diagram(page, tokens[i].content, index))
        except Exception as exc:
            raise ValueError(f"Chart {index + 1}: {exc}") from exc
        return f'<figure data-chart="{index}"></figure>'

    def image(tokens, i, *_):
        # Match decodeURI: encoded reserved delimiters are distinct asset keys.
        uri = tokens[i].attrGet("src")
        key = "".join(unquote(part, errors="strict") if i % 2 == 0 else part
                      for i, part in enumerate(re.split(r"(%(?:2[346BCF]|3[ABDF]|40))", uri, flags=re.I)))
        if key not in assets:
            raise ValueError(f"Missing authorized image: {key}")
        path = Path(assets[key])
        mime = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}.get(path.suffix.lower())
        if not mime or str(path).startswith(("//", "\\\\")):
            raise ValueError("Use local PNG, JPEG or WebP")
        return f'<img src="data:image/{mime};base64,{encode(path.read_bytes())}">'

    def link(tokens, i, *_):
        href = tokens[i].attrGet("href") or ""
        return f'<a href="{escape(href)}">' if re.match("https?://", href, re.I) else "<a>"

    md.renderer.rules.update(image=image, link_open=link, fence=fence)
    env = {}
    tokens = md.parse(source, env)
    for i, token in enumerate(tokens):
        if i < 2 or token.type != "inline" or not token.children or tokens[i-1].type != "paragraph_open":
            continue
        first = token.children[0]
        if first.type != "text":
            continue
        parent = tokens[i-2]
        if parent.type == "list_item_open":
            first.content = re.sub(r"^\[([ xX])\] ", lambda m: "☐ " if m[1] == " " else "☑ ", first.content)
        alert = re.fullmatch(r"\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", first.content)
        if parent.type == "blockquote_open" and alert:
            first.content = alert[1]
            parent.attrSet("class", "alert " + alert[1])
    return md.renderer.render(tokens, md.options, env)


def filled(value):
    return isinstance(value, str) and value.strip()


def compose(doc, page, images):
    if not isinstance(doc, dict) or doc.keys() - {"mode", "layout", "title", "sections"}:
        raise ValueError("Invalid edition fields")
    layout, mode, title = doc["layout"], doc["mode"], doc.get("title", "")
    book = layout == "booklet"
    if (mode, layout) not in {("verbatim", "original"), ("light", "report"), ("deep", "report"),
                              ("light", "booklet"), ("deep", "booklet")}:
        raise ValueError("Invalid mode/layout")
    if (book or "title" in doc) and not filled(title):
        raise ValueError("Missing title")
    if not isinstance(doc["sections"], list) or not doc["sections"]:
        raise ValueError("Missing sections")
    ids, articles, toc, last = set(), [], [], None
    for n, item in enumerate(doc["sections"], 1):
        try:
            if not isinstance(item, dict) or item.keys() - {"id", "title", "body", "group", "assets"}:
                raise ValueError("Invalid fields")
            if not filled(item.get("id")) or item["id"] in ids:
                raise ValueError("Invalid or duplicate id")
            ids.add(item["id"])
            group, label, assets = item.get("group"), item.get("title"), item.get("assets", {})
            if (book or "title" in item) and not filled(label):
                raise ValueError("Missing chapter title")
            if ("group" in item and not filled(group)) or (mode == "verbatim" and (group or label)):
                raise ValueError("Invalid group or heading")
            if not isinstance(assets, dict) or any(not filled(p) or not Path(p).is_absolute()
                                                   or p.startswith(("//", "\\\\")) for p in assets.values()):
                raise ValueError("Expected local absolute image mappings")
            body = markup(item["body"], assets, page, images)
            body = re.sub(r' (href="#|id=")(fn(?:ref)?\d+(?::\d+)?)"', rf' \g<1>{n}-\2"', body)
            start = n > 1 and (mode == "verbatim" or (book and (not group or group != last)))
            last = group
            classes = ("start " if start else "") + ("grouped" if book and group else "")
            if label:
                text = (f"<span>{n:02}</span>" if book else "") + escape(label)
                toc.append(f"<li>{text}</li>")
                body = f"<h2>{text}</h2>" + body
            articles.append(f'<article class="{classes}">{body}</article>')
        except Exception as exc:
            raise ValueError(f"Section {n}: {exc}") from exc
    heading = f"<h1>{escape(title)}</h1>" if title and layout != "original" else ""
    front = '<header><div class="hills"></div>' + heading + "<ol>" + "".join(toc) + "</ol></header>" if book else heading
    return front + "".join(articles)


def save(target, data):
    for i in range(1_000_000):
        path = target if not i else target.with_name(f"{target.stem} ({i}).pdf")
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0), 0o600)
        except FileExistsError:
            continue
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
        except BaseException:
            path.unlink(missing_ok=True)
            raise
        return str(path.absolute())
    raise FileExistsError(target)


def render(source, target, assets=None, *, writer=save):
    target = Path(target)
    if target.suffix.lower() != ".pdf":
        raise ValueError("Expected PDF output")
    edition = isinstance(source, dict)
    layout = source["layout"] if edition else ""
    images = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=locate(pw.chromium))
        try:
            engine = browser.new_page(offline=True, viewport={"width": 760, "height": 800})
            engine.route("**/*", lambda route: route.abort())
            body = compose(source, engine, images) if edition else markup(source, assets or {}, engine, images)
            css = FORMAT.get_style_defs("pre") + read(ROOT / "print.css")
            if 'class="katex' in body:
                css += re.sub(r"url\(fonts/([\w.-]+\.woff2)\)[^;}]+",
                              lambda m: "url(data:font/woff2;base64," + encode((KATEX / "fonts" / m[1]).read_bytes()) + ") format('woff2')",
                              read(KATEX / "katex.min.css"))
            if edition:
                css += read(EDITION)
            if layout == "booklet":
                css += "@page {size:A5;margin:12mm 12mm 15mm; @bottom-center {content:counter(page);font:10pt Georgia;color:#906943}} @page:first {@bottom-center {content:none}}"
            page = browser.new_page(offline=True, java_script_enabled=False)
            page.route("**/*", lambda route: route.abort())
            page.emulate_media(media="print")
            title = escape(source.get("title", "")) if edition else ""
            page.set_content(f'<!doctype html><html lang="zh"><meta charset="utf-8">{CSP}<title>{title}</title>'
                             f'<style>{css}</style><body class="{layout}">{body}</body></html>')
            page.evaluate("(" + read(ROOT / "prepare.js") + ")", images)
            if not edition and page.evaluate("""[...document.body.children].some(el=>
                    !el.matches('.wide,style') && el.scrollWidth>document.body.clientWidth+1)"""):
                raise ValueError("Content exceeds page width")
            pdf = page.pdf(format="A5" if layout == "booklet" else "A4", prefer_css_page_size=True, print_background=True)
        finally:
            browser.close()
    return writer(target, pdf)
