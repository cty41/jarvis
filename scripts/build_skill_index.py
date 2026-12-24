"""Build the Jarvis-only selection card without scanning host directories."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def distinct(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate index key")
    return obj


def fingerprint(root, name):
    text = (root / name / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.S)
    if not header or not re.search(r"(?m)^name: " + re.escape(name) + r"$", header[1]):
        raise ValueError(f"Skill name mismatch: {name}")
    desc = re.search(r"(?m)^description:[^\n]*(?:\n[ \t]+[^\n]*)*", header[1])
    if not desc:
        raise ValueError(f"Missing description: {name}")
    return hashlib.sha256(desc[0].encode("utf-8")).hexdigest()


def review(root, name):
    """Record one maintainer decision, never rewrite the capability hint."""
    manifest = json.loads((root / "scripts/install-skills.json").read_text(encoding="utf-8"))
    names = set(manifest["defaultSkills"] + manifest["scopeGuardSkills"])
    if not re.fullmatch("[a-z0-9-]+", name):
        raise ValueError("Invalid skill name")
    path = root / "scripts/skill-descriptions.json"
    records = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=distinct) if path.exists() else {}
    if name in names:
        records[name] = fingerprint(root, name)
    elif name in records and not (root / name / "SKILL.md").exists():
        del records[name]
    else:
        raise ValueError(f"Unknown skill: {name}")
    path.write_text(json.dumps(records, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def build(root=ROOT):
    def read(name):
        return json.loads((root / "scripts" / name).read_text(encoding="utf-8"), object_pairs_hook=distinct)

    manifest = read("install-skills.json")
    groups = read("skill-index.json")
    aliases = groups.pop("aliases")
    default = set(manifest["defaultSkills"])
    names = default.union(manifest["scopeGuardSkills"])
    actual = {p.parent.name for p in root.glob("*/SKILL.md")}
    keys = [key for group in groups.values() for key in group]
    if len(keys) != len(set(keys)) or set(keys).intersection(aliases):
        raise ValueError("Duplicate skill")
    if names != actual or names != set(keys).union(aliases):
        raise ValueError("Skill manifest, checkout and index disagree")
    records = read("skill-descriptions.json")
    changed = {name for name in names if records.get(name) != fingerprint(root, name)}
    changed.update(set(records) - names)
    if changed:
        raise ValueError("Review skill-index.json hints, then use --review NAME for: " + ", ".join(sorted(changed)))
    for target, note in aliases.values():
        if target not in keys or not note:
            raise ValueError("Alias must point directly to a capability")
    lines = ["# Jarvis | Check availability; respect permissions"]
    for group, entries in groups.items():
        lines.append("\n## " + group)
        for name, hint in entries.items():
            if not hint.strip() or "\n" in hint:
                raise ValueError(f"Expected one line for {name}")
            label = name + (" (optional)" if name not in default else "")
            for alias, (target, note) in aliases.items():
                if name == target:
                    label += f" [alias {alias}: {note}]"
            lines.append(f"- {label}: {hint}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--review", metavar="NAME", help="Record one reviewed description without rebuilding")
    args = parser.parse_args()
    if args.review is not None:
        review(ROOT, args.review)
        raise SystemExit(0)
    output = ROOT / "skills-index.md"
    content = build()
    if args.check:
        if output.read_text(encoding="utf-8") != content:
            raise SystemExit("Stale skills-index.md")
    else:
        output.write_text(content, encoding="utf-8", newline="\n")
