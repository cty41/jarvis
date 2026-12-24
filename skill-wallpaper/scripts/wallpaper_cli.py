"""Generate a verified Jarvis wallpaper outside the checkout."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import sys

import windows_desktop as desktop

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("jarvis_blueprint", ROOT / "tools/wallpaper/wallpaper.py")
# The renderer uses dataclasses with postponed annotations.
art = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = art
spec.loader.exec_module(art)


def check_layout(entries, size):
    width, height = size
    if min(size) < 320 or width * height > 40_000_000:
        raise ValueError("Use at least 320 pixels per side and at most 40 megapixels")
    if not entries:
        raise ValueError("Empty wallpaper selection")
    m = art._metrics(size)
    if m["trigger_size"] < 12:
        raise ValueError("Display too small for readable labels (12 px minimum)")
    fonts = {key: art.ImageFont.truetype(art.resolve_font_path(kind), m[key + "_size"])
             for key, kind in [("index", "mono"), ("name", "mono"), ("trigger", "cjk")]}
    for n, (card, box) in enumerate(zip(entries, art.layout(size, entries)), 1):
        if box.x < 0 or box.y < m["top"] or box.x + box.w >= width or box.y + box.h >= m["bottom"]:
            raise ValueError(f"Card outside canvas: {card['name']}")
        y = m["pad"]
        for key, font in fonts.items():
            text = f"{n:02d}" if key == "index" else card[key]
            left, top, right, bottom = font.getbbox(text)
            if (len(text.splitlines()) != 1 or "\n" in text or "\r" in text
                    or left + m["pad"] < 0 or right + m["pad"] > box.w
                    or y + top < 0 or y + bottom > box.h):
                raise ValueError(f"Text does not fit: {card['name']} ({key})")
            y += int(art.LINE_BOX * m[key + "_size"])


def verify(path, size):
    with art.Image.open(path) as image:
        if image.format != "PNG" or image.size != size:
            raise ValueError("Unexpected PNG size or format")
        image.load()


def generate(size, out):
    if art.Image is None:
        raise RuntimeError("Missing Pillow. Run scripts/setup.ps1 -Group wallpaper")
    entries = art.load_skills()
    art.validate_skills(entries)
    check_layout(entries, size)
    target = Path(out).expanduser().absolute()
    if target.suffix.lower() != ".png" or target.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a PNG outside the Jarvis checkout")
    target = target.parent.resolve() / target.name
    if target.is_relative_to(ROOT):
        raise ValueError("Output directory is inside the checkout")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        draft = Path(temp) / "wallpaper.png"
        art.render(entries, size, draft)
        verify(draft, size)
        for i in range(10000):
            path = target if not i else target.with_name(f"{target.stem} ({i}).png")
            try:
                stream = path.open("xb")
            except FileExistsError:
                continue
            try:
                with stream, draft.open("rb") as source:
                    shutil.copyfileobj(source, stream)
                verify(path, size)
            except BaseException:
                path.unlink(missing_ok=True)
                raise
            return path, len(entries)
    raise FileExistsError("No free wallpaper name")


def run(args):
    explicit = args.width is not None
    if explicit != (args.height is not None):
        raise ValueError("Supply both --width and --height")
    screens = None
    if not explicit or args.apply:
        try:
            screens = desktop.monitors()
        except (OSError, AttributeError) as exc:
            if not explicit:
                raise OSError("Cannot detect primary monitor. Supply --width and --height") from exc
    size = (args.width, args.height) if explicit else screens[0][2:4]
    target = args.out or desktop.pictures() / f"jarvis-skills-{size[0]}x{size[1]}.png"
    path, count = generate(size, target)
    report = dict(path=str(path), size=size, cards=count, applied=False,
                  target="explicit" if explicit else "primary")
    if screens:
        report["displays"] = [s[2:4] for s in screens]
    if args.apply:
        try:
            verify(path, size)
            desktop.apply(path, size, screens)
        except (OSError, ValueError, AttributeError) as exc:
            report.update(applied=None, error=str(exc))
            return report, 2
        report.update(applied=True, target="all")
    return report, 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--apply", action="store_true")
    try:
        report, code = run(parser.parse_args(argv))
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        report, code = {"error": str(exc), "applied": False}, 1
    print(json.dumps(report, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
