"""Install pinned browser data only. Never execute package installers."""
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
LOCK = ROOT / "package-lock.json"
CACHE = Path(sys.prefix) / "jarvis-static" / hashlib.sha256(LOCK.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate asset field")
    return result


def valid(directory=CACHE):
    try:
        manifest = json.loads((ROOT / "browser-assets.json").read_bytes(), object_pairs_hook=unique_fields)
        if manifest["lock"] != hashlib.sha256(LOCK.read_bytes().replace(b"\r\n", b"\n")).hexdigest():
            return False
        required = {"mermaid/LICENSE", "katex/LICENSE", "mermaid/dist/mermaid.min.js",
                    "katex/dist/katex.min.css", "katex/dist/katex.min.js"}
        css = (directory / "katex/dist/katex.min.css").read_text("utf8")
        fonts = set(re.findall(r"url\((fonts/[\w.-]+\.woff2)\)", css))
        if not fonts or set(manifest["files"]) != required | {"katex/dist/"+f for f in fonts}:
            return False
        return all((directory / name / "ready").is_file() for name in ("katex", "mermaid")) and all(
            hashlib.sha256((directory / rel).read_bytes()).hexdigest() == sha
            for rel, sha in manifest["files"].items())
    except (OSError, KeyError, TypeError, ValueError):
        return False


def prepare():
    if valid(CACHE):
        return
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE.parent) as temp:
        stage = Path(temp) / "stage"
        download(stage)
        if not valid(stage):
            raise ValueError("Browser asset manifest mismatch. Restore matching lock and manifest")
        # Retain the previous directory until the verified stage is in place.
        backup = Path(temp) / "previous"
        if CACHE.exists():
            CACHE.rename(backup)
        try:
            stage.rename(CACHE)
        except OSError:
            if backup.exists():
                backup.rename(CACHE)
            raise


def download(stage):
    packages = json.loads(LOCK.read_bytes())["packages"]
    for name, pattern in [
        ("katex", r"dist/(?:katex\.min\.(?:js|css)|fonts/[\w.-]+\.woff2)"),
        ("mermaid", r"dist/mermaid\.min\.js"),
    ]:
        dest = stage / name
        meta = packages["node_modules/" + name]
        url = meta["resolved"]
        if not url.startswith("https://registry.npmjs.org/" + name + "/-/"):
            raise ValueError("Unexpected package source")
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read()
        digest = base64.b64encode(hashlib.sha512(data).digest()).decode()
        if "sha512-" + digest != meta["integrity"]:
            raise ValueError("Integrity mismatch: " + name)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as bundle:
            for entry in bundle:
                rel = entry.name.removeprefix("package/")
                if entry.isfile() and re.fullmatch(pattern + r"|(?:LICENSE|NOTICE)[\w.-]*", rel):
                    target = dest / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(bundle.extractfile(entry).read())
        if not (dest / "dist" / (name + ".min.js")).is_file():
            raise ValueError("Missing browser script: " + name)
        (dest / "ready").touch()


if __name__ == "__main__":
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Run scripts/setup.ps1 -Group pdf in an isolated environment")
    prepare()
