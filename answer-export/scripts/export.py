"""Local UTF-8 document export. Markdown uses only the standard library."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import sys

ROOT = Path(__file__).resolve().parents[2]
legacy = runpy.run_path(str(ROOT / "answer-to-pdf/scripts/export.py"))


def exclusive(path):
    return os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0), 0o600), "wb")


def write_checked(path, stream, data):
    try:
        with stream:
            stream.write(data)
        if path.read_bytes() != data:
            raise OSError(f"Verification failed: {path}")
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def candidates(target):
    for i in range(1000000):
        yield target if not i else target.with_name(f"{target.stem} ({i}){target.suffix}")
    raise FileExistsError(target)


def write_md(target, data):
    for path in candidates(target.absolute()):
        try:
            stream = exclusive(path)
        except FileExistsError:
            continue
        write_checked(path, stream, data)
        return path


def publish_pair(target, data, pdf):
    """Reserve both names exclusively after rendering; retry only name collisions."""
    for md in candidates(target.absolute().with_suffix(".md")):
        doc = md.with_suffix(".pdf")
        try:
            first = exclusive(md)
        except FileExistsError:
            continue
        try:
            second = exclusive(doc)
        except BaseException as error:
            first.close()
            md.unlink()
            if isinstance(error, FileExistsError):
                continue
            raise
        try:
            write_checked(md, first, data)
        except BaseException:
            second.close()
            doc.unlink()
            raise
        try:
            write_checked(doc, second, pdf)
        except Exception as exc:
            raise PartialExport(md, exc) from exc
        return md, doc


class PartialExport(RuntimeError):
    def __init__(self, md, error):
        super().__init__(f"Partial export: Markdown retained at {md}; PDF failed: {error}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=["md", "pdf", "both"], default="md")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--messages", action="store_true")
    source.add_argument("--log", type=Path)
    source.add_argument("--plain", action="store_true")
    for name in ("id", "match", "turn", "title", "assets", "out"):
        parser.add_argument("--" + name)
    a = parser.parse_args()
    if bool(a.log) != bool(a.id) or (any(x is not None for x in (a.turn, a.match)) and not (a.messages or a.log)):
        parser.error("Use --log with --id; select only from verified messages")
    if a.assets and a.format == "md":
        parser.error("--assets only maps authorized PDF resources")
    data = a.log.read_bytes() if a.log else sys.stdin.buffer.read()
    body = data.decode("utf-8-sig")
    if a.log or a.messages:
        turns = legacy["codex_turns"](body, a.id) if a.log else json.loads(body, object_pairs_hook=legacy["unique_mapping"])
        body = legacy["select"](turns, a.match, a.turn)
        data = body.encode("utf-8")
    if not body.strip() or "\x00" in body:
        raise ValueError("Supply complete UTF-8 text")
    target = Path(a.out) if a.out else (Path.home() / legacy["filename"](body, a.title or "")).with_suffix(".pdf" if a.format == "pdf" else ".md")
    if target.suffix.lower() not in ((".md", ".pdf") if a.format == "both" else ("." + a.format,)):
        parser.error("Match --out extension to --format; both accepts .md or .pdf")
    if a.plain:
        fence = "~" * max([3] + [len(run) + 1 for run in re.findall("~+", body)])
        body = fence + "\n" + body + ("" if body.endswith("\n") else "\n") + fence + "\n"
        data = body.encode("utf-8")
    if a.format == "md":
        print(write_md(target, data))
        return
    try:
        assets = json.loads(Path(a.assets).read_bytes(), object_pairs_hook=legacy["unique_mapping"]) if a.assets else {}
        if a.format == "pdf":
            print(legacy["render"](body, target, assets))
            return
        pair = legacy["render"](body, target.with_suffix(".pdf"), assets,
                                writer=lambda path, pdf: publish_pair(path, data, pdf))
    except PartialExport:
        raise
    except Exception as exc:
        if a.format == "both":
            md = write_md(target.with_suffix(".md"), data)
            raise PartialExport(md, exc) from exc
        raise
    print(*pair, sep="\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        raise SystemExit(str(error)) from error
