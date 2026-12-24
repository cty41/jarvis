#!/usr/bin/env python3
"""Render a desktop wallpaper cheat-sheet for selected Jarvis skills.

Reads ``skills.json`` (name + one-line trigger), draws a blueprint grid, and
writes a PNG. The script only writes the file given by ``--out``; it never
touches system wallpaper settings.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # Pillow is only needed for rendering, not for layout
    Image = ImageDraw = ImageFont = None

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_FILE = Path(__file__).with_name("skills.json")

CANVAS = (3840, 2160)
COLUMNS = 2
GRID_MINOR = 40
GRID_MAJOR = 240
MAX_TRIGGER_CHARS = 28

ICON_SAFE_LEFT = 520
MARGIN = 160
TITLE_HEIGHT = 260
FOOTER_HEIGHT = 140
GAP = 48
PADDING = 56
LINE_BOX = 1.3

BASE = (11, 42, 74, 255)
MINOR_LINE = (36, 92, 148, 90)
MAJOR_LINE = (58, 128, 190, 140)
CARD_FILL = (6, 22, 42, 200)
CARD_EDGE = (127, 214, 255, 120)
TITLE = (255, 255, 255, 255)
SUBTITLE = (127, 214, 255, 220)
NAME = (127, 214, 255, 255)
TRIGGER = (232, 242, 255, 255)
DIM = (127, 214, 255, 150)

FONT_CANDIDATES = {
    "cjk": [
        "C:/Windows/Fonts/msyh.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ],
    "mono": [
        "C:/Windows/Fonts/consolab.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ],
}


@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    w: int
    h: int


def load_skills(path: Path = SKILLS_FILE) -> list[dict]:
    with Path(path).open(encoding="utf-8") as handle:
        entries = json.load(handle)
    if Path(path).resolve() == SKILLS_FILE.resolve():
        validate_primary_names(entries)
    return entries


def validate_primary_names(entries: list[dict]) -> None:
    index = json.loads((REPO_ROOT / "scripts/skill-index.json").read_text(encoding="utf-8"))
    primary = {name for group, skills in index.items() if group != "aliases" for name in skills}
    for entry in entries:
        name = entry.get("name")
        if name not in primary:
            raise ValueError(f"Default wallpaper requires a primary skill name: {name}")


def validate_skills(entries: list[dict], repo_root: Path = REPO_ROOT) -> None:
    seen: set[str] = set()
    for entry in entries:
        name = str(entry.get("name", "")).strip()
        trigger = str(entry.get("trigger", "")).strip()
        if not name:
            raise ValueError("skill 条目缺少 name")
        if name in seen:
            raise ValueError(f"重复的 skill：{name}")
        seen.add(name)
        if not (Path(repo_root) / name / "SKILL.md").is_file():
            raise ValueError(f"仓库中找不到 {name}/SKILL.md")
        if not trigger:
            raise ValueError(f"{name} 缺少触发语")
        if len(trigger) > MAX_TRIGGER_CHARS:
            raise ValueError(f"{name} 的触发语超过 {MAX_TRIGGER_CHARS} 字（实际 {len(trigger)}）")


def resolve_font_path(kind: str, candidates: list[str] | None = None) -> Path:
    paths = candidates if candidates is not None else FONT_CANDIDATES[kind]
    for candidate in paths:
        if Path(candidate).is_file():
            return Path(candidate)
    raise FileNotFoundError(f"找不到可用的 {kind} 字体，候选：{', '.join(paths)}")


def _require_pillow() -> None:
    if Image is None:
        raise RuntimeError("需要 Pillow：pip install pillow")


def _metrics(size: tuple[int, int]) -> dict[str, int | float]:
    scale = min(size[0] / CANVAS[0], size[1] / CANVAS[1])
    return {
        "scale": scale,
        "left": int((ICON_SAFE_LEFT + 40) * scale),
        "right": size[0] - int(MARGIN * scale),
        "top": int(TITLE_HEIGHT * scale),
        "bottom": size[1] - int(FOOTER_HEIGHT * scale),
        "gap": max(1, int(GAP * scale)),
        "pad": max(1, int(PADDING * scale)),
        "index_size": max(1, int(40 * scale)),
        "name_size": max(1, int(76 * scale)),
        "trigger_size": max(1, int(48 * scale)),
    }


def layout(size: tuple[int, int], entries: list[dict]) -> list[Rect]:
    m = _metrics(size)
    rows = -(-len(entries) // COLUMNS)
    card_w = (m["right"] - m["left"] - m["gap"] * (COLUMNS - 1)) // COLUMNS
    text_h = int(LINE_BOX * (m["index_size"] + m["name_size"] + m["trigger_size"]))
    card_h = m["pad"] * 2 + text_h
    block_h = rows * card_h + m["gap"] * (rows - 1)
    top = m["top"] + max(0, (m["bottom"] - m["top"] - block_h) // 2)

    rects = []
    for index in range(len(entries)):
        row, column = divmod(index, COLUMNS)
        rects.append(
            Rect(
                x=m["left"] + column * (card_w + m["gap"]),
                y=top + row * (card_h + m["gap"]),
                w=card_w,
                h=card_h,
            )
        )
    return rects


def blueprint_grid(size: tuple[int, int]):
    _require_pillow()
    width, height = size
    canvas = Image.new("RGBA", size, BASE)
    lines = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(lines)
    for x in range(0, width + 1, GRID_MINOR):
        major = x % GRID_MAJOR == 0
        draw.line([(x, 0), (x, height)], fill=MAJOR_LINE if major else MINOR_LINE, width=2 if major else 1)
    for y in range(0, height + 1, GRID_MINOR):
        major = y % GRID_MAJOR == 0
        draw.line([(0, y), (width, y)], fill=MAJOR_LINE if major else MINOR_LINE, width=2 if major else 1)
    return Image.alpha_composite(canvas, lines).convert("RGB")


def render(entries: list[dict], size: tuple[int, int] = CANVAS, out_path: Path | None = None, stamp: bool = False):
    _require_pillow()
    m = _metrics(size)
    scale = m["scale"]
    base = blueprint_grid(size).convert("RGBA")
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    title_font = ImageFont.truetype(resolve_font_path("mono"), max(1, int(110 * scale)))
    sub_font = ImageFont.truetype(resolve_font_path("cjk"), max(1, int(46 * scale)))
    index_font = ImageFont.truetype(resolve_font_path("mono"), m["index_size"])
    name_font = ImageFont.truetype(resolve_font_path("mono"), m["name_size"])
    trigger_font = ImageFont.truetype(resolve_font_path("cjk"), m["trigger_size"])
    footer_font = ImageFont.truetype(resolve_font_path("cjk"), max(1, int(28 * scale)))

    title_y = int(80 * scale)
    draw.text((m["left"], title_y), "JARVIS SKILLS", font=title_font, fill=TITLE)
    draw.text((m["left"], title_y + int(LINE_BOX * 110 * scale)), "什么时候该想起它", font=sub_font, fill=SUBTITLE)

    for number, (entry, rect) in enumerate(zip(entries, layout(size, entries)), start=1):
        draw.rounded_rectangle(
            [rect.x, rect.y, rect.x + rect.w, rect.y + rect.h],
            radius=max(1, int(24 * scale)),
            fill=CARD_FILL,
            outline=CARD_EDGE,
            width=max(1, int(2 * scale)),
        )
        x = rect.x + m["pad"]
        y = rect.y + m["pad"]
        draw.text((x, y), f"{number:02d}", font=index_font, fill=DIM)
        y += int(LINE_BOX * m["index_size"])
        draw.text((x, y), entry["name"], font=name_font, fill=NAME)
        y += int(LINE_BOX * m["name_size"])
        draw.text((x, y), entry["trigger"], font=trigger_font, fill=TRIGGER)

    footer = "内容见 tools/wallpaper/skills.json"
    if stamp:
        footer += f" · 生成于 {date.today().isoformat()}"
    draw.text(
        (m["left"], size[1] - int(FOOTER_HEIGHT * scale) + int(40 * scale)),
        footer,
        font=footer_font,
        fill=DIM,
    )

    image = Image.alpha_composite(base, overlay).convert("RGB")
    if out_path is not None:
        image.save(out_path)
    return image


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成 Jarvis skill 速查壁纸")
    parser.add_argument("--out", required=True, type=Path, help="输出 PNG 路径（建议放在仓库外）")
    parser.add_argument("--width", type=int, default=CANVAS[0])
    parser.add_argument("--height", type=int, default=CANVAS[1])
    parser.add_argument("--skills", type=Path, default=SKILLS_FILE)
    parser.add_argument("--stamp", action="store_true", help="在脚注里写上生成日期")
    args = parser.parse_args(argv)

    entries = load_skills(args.skills)
    validate_skills(entries)
    out_path = args.out.expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    render(entries, (args.width, args.height), out_path, stamp=args.stamp)
    print(f"wrote {out_path} ({args.width}x{args.height}, {len(entries)} skills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
