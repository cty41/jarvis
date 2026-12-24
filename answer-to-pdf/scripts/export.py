"""Export verified final messages, strict UTF-8 source, or an edited collection."""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/pdf-render"))


def render(*args, **kwargs):
    from render import render as render_pdf
    return render_pdf(*args, **kwargs)



def codex_turns(log, identity):
    records = [json.loads(line) for line in re.split(r"\r?\n", log.rstrip("\r\n"))]
    if not identity or not records or records[0]["type"] != "session_meta" or records[0]["payload"]["id"] != identity:
        raise ValueError("Thread mismatch")
    turns, current = [], None
    for record in records:
        kind, p = record["type"], record.get("payload", {})
        if kind == "event_msg" and p["type"] == "thread_rolled_back":
            raise ValueError("Rolled back thread. Supply source directly")
        if kind == "event_msg" and p["type"] == "task_started":
            current = dict(id=p["turn_id"], prompt="")
        if not current:
            continue
        if kind == "response_item" and p.get("type") == "message" and p.get("role") == "user":
            for part in p["content"]:
                if part["type"] == "input_text" and not part["text"].startswith(("# AGENTS.md instructions for ", "<skill>", "<environment_context>")):
                    current["prompt"] += part["text"] + "\n"
        if kind == "event_msg" and p["type"] == "task_complete":
            if not p.get("turn_id") or current["id"] != p["turn_id"]:
                raise ValueError("Incomplete turn")
            turns.append(dict(current, text=p.get("last_agent_message")))
            current = None
    return turns


DOCUMENT_LINK = re.compile(r"\[([^\]\n]*)\]\((?:[^()\n]|\([^()\n]*\))*?\.(?:md|pdf)(?:[?#][^)\n]*)?\)", re.I)
EXPORT_PROMPT = re.compile(r"answer-(?:export|to-pdf)|导出|保存|另存|下载|生成|转成|重做|\b(?:export|download|generate|save|create)\b", re.I)
SUCCESS = re.compile(
    r"(?:(?:Markdown|MD|PDF)\s*)?(?:已|成功|已成功)(?:重新)?(?:导出|保存|生成|下载|更新)(?:\s*(?:Markdown|MD|PDF))?"
    r"|(?:successfully )?(?:saved|exported|generated|created) (?:the |your )?(?:Markdown|MD|PDF)"
    r"|(?:Markdown|MD|PDF) (?:(?:is|was|has been) )?(?:ready|saved|exported|generated|created)", re.I)
FAILURE = re.compile(
    r"(?:(?:Markdown|MD|PDF)\s*)?(?:导出|保存|生成|下载)?\s*(?:Markdown|MD|PDF)?\s*(?:失败|未成功)"
    r"|无法(?:导出|保存|生成|下载)\s*(?:Markdown|MD|PDF)?"
    r"|(?:(?:Markdown|MD|PDF) )?(?:(?:export|generation|save|download) )?(?:has )?failed"
    r"|(?:failed to|unable to|could not) (?:export|save|generate|download)(?: (?:the )?(?:Markdown|MD|PDF))?", re.I)


def receipt(item):
    """Only skip pure delivery notices. Never silently cross a failed delivery."""
    text = (item.get("text") or "").strip()
    if not text or item.get("truncated"):
        return False
    links = DOCUMENT_LINK.findall(text)
    rest = DOCUMENT_LINK.sub("", text).strip(" \t\r\n|·,，。.!！:：")
    if links and not rest and all(re.match(r"下载|查看|打开|领取|(?:download|view|open)\b", label, re.I) for label in links):
        return True
    requested = EXPORT_PROMPT.search(item.get("prompt", ""))
    if requested or links or re.search(r"Markdown|\b(?:MD|PDF)\b", rest, re.I):
        if links and not rest and requested:
            raise ValueError("Ambiguous document link. Specify the intended turn")
        parts = [part.strip() for part in re.split(r"[;；，,。\n!！|]+|\.\s+", rest) if part.strip()]
        if parts and all(SUCCESS.fullmatch(part) or FAILURE.fullmatch(part) for part in parts):
            if any(FAILURE.fullmatch(part) for part in parts):
                raise ValueError("Document delivery failed. Specify the intended turn")
            return bool(requested or links or re.search(r"Markdown|MD|PDF", rest, re.I))
    return _pdf_receipt(item)


def _pdf_receipt(item):
    text = (item.get("text") or "").strip()
    if item.get("truncated") or not text:
        return False
    requested = re.search(r"answer-to-pdf|(?:生成|导出|下载|转成|另存|重做).*pdf|重新导出", item.get("prompt", ""), re.I)
    link = r"\[([^\]\n]*)\]\((?:[^()\n]|\([^()\n]*\))*?\.pdf(?:[?#][^)\n]*)?\)"
    single = re.fullmatch(link, text, re.I)
    if single and re.match(r"下载|查看|打开|领取|(?:download|view|open)\b", single[1], re.I):
        return True
    english = re.search(r"\b(?:export|download|generate|save|create)\b.*\bpdf\b", item.get("prompt", ""), re.I)
    requested = bool(requested or english)
    if requested and single:
        raise ValueError("Ambiguous PDF link. Specify the intended turn")
    if requested:
        status = re.sub(link, "", text, flags=re.I).strip()
        # Classify only standalone notices. A diagnosis can discuss the
        # failure and include the very same download link.
        notice = status.strip(" \t\r\n。.!！:：")
        action = r"(?:export|download|generate|save|create)"
        if re.fullmatch(
            rf"(?:(?:the )?(?:pdf )?(?:export|generation|download|save|creation)?\s*(?:has )?failed"
            rf"|(?:failed to|could not|unable to) {action}(?: (?:the |a )?pdf)?"
            r"|(?:PDF\s*)?(?:生成|导出|下载|保存)?\s*(?:PDF\s*)?(?:失败|未成功)"
            r"|无法(?:生成|导出|下载|保存)\s*(?:PDF)?)", notice, re.I):
            raise ValueError("PDF delivery failed. Specify the intended turn")
        if re.fullmatch(r"(?:PDF\s*)?(?:已|成功|已成功)(?:重新)?(?:生成|导出|下载|保存|更新)\s*(?:PDF)?", notice, re.I):
            return True
        if re.fullmatch(r"(?:successfully )?(?:generated|exported|saved|created) (?:your |the )?pdf[.!\\s:]*", status, re.I):
            return True
        if re.fullmatch(r"(?:your |the )?pdf (?:is |was |has been )?(?:successfully )?"
                        r"(?:generated|exported|saved|created|ready)(?: successfully)?[.!\s:]*", status, re.I):
            return True
    if not requested or not re.search(r"\.pdf\b|已(?:重新)?(?:生成|导出|更新|保存).*PDF", text, re.I):
        return False
    rest = re.sub(link, "", text, flags=re.I)
    rest = re.sub(r"(?:[A-Za-z]:[\\/]|/)[^\n。，]*?\.pdf(?=\s|$)|^[\w.-]+\.pdf$", "", rest, flags=re.M | re.I)
    return not re.sub(r"PDF|已|成功|重新|再次|完成|生成|更新|导出|保存|下载|文件|链接|原文|共|页|大小|KB|MB|[\s\d，。：:,.()（）*]", "", rest, flags=re.I)


def select(turns, match=None, turn=None):
    if match is not None and turn is not None:
        raise ValueError("Choose match or turn")
    if match is not None:
        hits = [i for i, item in enumerate(turns) if match.strip() and match in item["prompt"]]
        if len(hits) != 1:
            raise ValueError(f"Choose a unique turn: {[i + 1 for i in hits]}")
        item = turns[hits[0]]
    elif turn is not None:
        if not re.fullmatch("[1-9][0-9]*", str(turn)) or int(turn) > len(turns):
            raise ValueError("Invalid turn")
        item = turns[int(turn)-1]
    else:
        item = next((t for t in reversed(turns) if not receipt(t)), {})
    if item.get("truncated") or not (item.get("text") or "").strip():
        raise ValueError("Supply the complete answer")
    return item["text"]


def filename(source, title=""):
    headings = re.findall(r"^#\s+(.+)$", source, re.M)
    first = source.lstrip()
    line = next((s for s in first.splitlines() if re.search(r"\w", s) and not s.lstrip().startswith(("~~~", "```"))), "")
    if len(headings) == 1 and first.startswith("# ") and not re.match(r"^#\s+(?:[一二三四五六七八九十\d]+[、.．]|第.+[章节])", first):
        title = headings[0]
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title.strip() or re.split("[。！？]", line)[0])
    name = re.sub(r'\s+', " ", re.sub(r'[<>:"/\\|?*\x00-\x1f#\x60]', " ", text)).strip().lstrip(". ")
    name = re.sub(r"\.pdf$", "", name, flags=re.I)[:30].rstrip(". ")
    if not name:
        raise ValueError("Supply --title")
    if re.fullmatch(r"(?:con|prn|aux|nul|com\d|lpt\d)(?:\..*)?", name, re.I):
        name = "_" + name
    return name + ".pdf"


def unique_mapping(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--messages", action="store_true")
    group.add_argument("--edition", action="store_true")
    group.add_argument("--log", type=Path)
    for key in ("id", "match", "turn", "out", "assets", "title"):
        parser.add_argument("--" + key)
    args = parser.parse_args()
    if bool(args.log) != bool(args.id) or ((args.match or args.turn) and not (args.log or args.messages)):
        parser.error("Use --log with --id and select only from verified messages")
    source = (args.log.read_bytes() if args.log else sys.stdin.buffer.read()).decode("utf-8-sig")
    if args.edition:
        if not args.out or args.assets or args.title:
            parser.error("Supply --out and put metadata inside the edition")
        doc = json.loads(source, object_pairs_hook=unique_mapping)
        if not isinstance(doc, dict):
            parser.error("Expected edition object")
        print(json.dumps(dict(file=render(doc, args.out), sections=len(doc["sections"]), warnings=[]), ensure_ascii=False))
    else:
        if args.messages or args.log:
            turns = json.loads(source) if args.messages else codex_turns(source, args.id)
            source = select(turns, args.match, args.turn)
        assets = json.loads(Path(args.assets).read_bytes(), object_pairs_hook=unique_mapping) if args.assets else {}
        default = Path.home() / filename(source, args.title or "") if not args.out else None
        print(render(source, args.out or default, assets))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        raise SystemExit(str(error)) from error
