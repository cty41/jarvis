"""Local audio settings and offline preflight."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import io
import wave
import tempfile

MODELS = ("small", "medium", "large-v3")


def config_path():
    return Path(os.getenv("XDG_CONFIG_HOME") or os.getenv("APPDATA") or
                Path.home() / ".config") / "jarvis" / "audio.json"


def resolve(model=None, ffmpeg=None):
    path = config_path()
    data = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    if not isinstance(data, dict):
        raise ValueError(f"Invalid settings: {path}")
    name = model or data.get("model", "medium")
    if name not in MODELS:
        raise ValueError(f"Invalid model in {path}: choose {MODELS}")
    binary = ffmpeg or data.get("ffmpeg", "ffmpeg")
    if not isinstance(binary, str) or not binary:
        raise ValueError(f"Invalid FFmpeg path in {path}")
    return name, binary


def save_settings(**updates):
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.loads(path.read_text("utf-8-sig")) if path.exists() else {}
    data.update(updates)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        handle.write(json.dumps(data).encode())
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def decode_probe(binary):
    stream = io.BytesIO()
    with wave.open(stream, "wb") as wav:
        wav.setparams((1, 2, 8000, 0, "NONE", ""))
        wav.writeframes(bytes(16000))
    decoded = subprocess.run([binary, "-loglevel", "error", "-i", "pipe:0",
                              "-f", "f32le", "-ar", "16000", "-ac", "1", "-"],
                             input=stream.getvalue(), capture_output=True, check=True, timeout=15)
    if len(decoded.stdout) != 64000:
        raise ValueError("Unexpected FFmpeg output length")


def load_model(name, download=False):
    from faster_whisper import WhisperModel
    if not download:
        from faster_whisper.utils import download_model
        snapshot = Path(download_model(name, local_files_only=True))
        # Missing tokenizers can otherwise trigger an online fallback.
        for item in ("model.bin", "config.json", "tokenizer.json"):
            if not (snapshot / item).stat().st_size:
                raise ValueError(f"Empty model file: {item}")
    return WhisperModel(name, compute_type="int8", local_files_only=not download)


def refresh_model(name):
    from huggingface_hub import snapshot_download
    snapshot_download(repo_id=f"Systran/faster-whisper-{name}", force_download=True,
                      allow_patterns=["config.json", "preprocessor_config.json", "model.bin",
                                      "tokenizer.json", "vocabulary.*"])


def prepare_model(name, download, free, estimate, repair=False):
    try:
        load_model(name)
    except Exception as error:
        # Tokenizer parsers and hub clients also raise non-ValueError exceptions.
        if not (download or repair):
            raise RuntimeError(f"Cannot load cached {name}: {error}") from error
        if free < estimate:
            raise RuntimeError("Insufficient disk space for model download")
        if repair:
            refresh_model(name)
        else:
            load_model(name, True)
        subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                        "--model", name, "--reload"], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--ffmpeg")
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()
    if args.reload or not (args.download or args.repair):
        os.environ["HF_HUB_OFFLINE"] = "1"
    if args.reload:
        load_model(args.model)
        return
    name, binary = resolve(args.model, args.ffmpeg)
    binary = shutil.which(binary) or binary
    issues = []
    try:
        subprocess.run([binary, "-version"], capture_output=True, check=True, timeout=10)
        decode_probe(binary)
        if args.save and args.ffmpeg:
            save_settings(ffmpeg=str(Path(binary).resolve()))
    except (OSError, ValueError, subprocess.SubprocessError):
        issues.append("install FFmpeg or correct --ffmpeg")
    from huggingface_hub.constants import HF_HUB_CACHE
    hub = Path(HF_HUB_CACHE)
    estimate = {"small": 500, "medium": 1500, "large-v3": 3100}[name] * 1000000
    existing = next(p for p in (hub, *hub.parents) if p.exists())
    free = shutil.disk_usage(existing).free
    loaded = False
    try:
        prepare_model(name, args.download, free, estimate, args.repair)
        loaded = True
        if args.save and args.model:
            save_settings(model=name)
    except Exception as error:
        issues.append(f"Cannot verify {name}: {error}. Check runtime and cache. "
                      "Authorize -DownloadModel for missing files or -RepairModel for damaged files.")
    print(json.dumps(dict(model=name, loaded=loaded, cache=str(hub), freeBytes=free,
                          estimatedBytes=estimate, source=f"Systran/faster-whisper-{name}", ffmpeg=binary, configured=config_path().exists(),
                          issues=issues)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
