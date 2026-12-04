import hashlib
import json
import msvcrt
import os
import re
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ALBUM_ID = r"[A-Za-z0-9]{5,16}"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".bmp"}
MARKER = ".imgur-album.json"
ARTSEE_HOSTS = {"artsee.cc", "www.artsee.cc"}
PAGE_NUMBER = re.compile(r"(?:(?:page|p)[ _-]*|第\s*)?([0-9]{1,9})(?=$|[ _.-]|页)", re.I)


def fetch(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=25) as response:
        return response.read(), response.headers.get_content_type()


def read_album(url):
    parts = urlsplit(url.strip())
    match = re.fullmatch(r"/a/(?:[\w-]+-)?(" + ALBUM_ID + r")/?", parts.path)
    if parts.scheme not in {"http", "https"} or parts.netloc.lower() not in {
        "imgur.com", "www.imgur.com", "m.imgur.com"
    } or not match:
        raise ValueError("请输入 Imgur 图集链接，格式为 https://imgur.com/a/…")
    album_id = match.group(1)
    body, _ = fetch(f"https://imgur.com/a/{album_id}/embed")
    html = body.decode("utf-8", errors="replace")
    start = re.search(r"(?m)^\s*album\s*:\s*(?=\{)", html)
    if not start:
        raise ValueError("无法读取图集。请确认链接可以公开访问。")
    album, _ = json.JSONDecoder().raw_decode(html[start.end():])
    listing = album["album_images"]
    entries = listing["images"]
    if album["id"] != album_id or not entries or len(entries) != int(listing["count"]):
        raise ValueError("Imgur 返回的图集清单不完整。")
    if len(entries) != int(album["num_images"]):
        raise ValueError("Imgur 返回的图集数量不一致。")
    return album, entries


def safe_name(title):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip().strip(". ")[:100].rstrip(". ")
    if re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[0-9¹²³]|LPT[0-9¹²³])(?:\..*)?", name):
        name = "_" + name
    return name


def atomic_write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".imgur-", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
            handle.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def archive_directory(root, album_id, title, marker_name=MARKER):
    base = safe_name(title) or album_id
    for candidate in root.iterdir():
        if candidate.is_symlink() or not candidate.is_dir():
            continue
        marker = candidate / marker_name
        if marker.is_file() and marker.read_text(encoding="utf-8") == album_id:
            return candidate

    for index in range(1000):
        suffix = "" if index == 0 else f" [{album_id}]" if index == 1 else f" [{album_id}-{index}]"
        candidate = root / (base + suffix)
        try:
            candidate.mkdir()
        except FileExistsError:
            continue
        atomic_write(candidate / marker_name, album_id.encode("utf-8"))
        return candidate
    raise ValueError("无法为图集分配独立文件夹。")


def image_signature(data, extension):
    if extension in {".jpg", ".jpeg"}:
        return data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9")
    if extension == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB\x60\x82")
    if extension == ".gif":
        return data.startswith((b"GIF87a", b"GIF89a")) and data.endswith(b";")
    if extension == ".webp":
        return data.startswith(b"RIFF") and data[8:12] == b"WEBP" and int.from_bytes(data[4:8], "little") + 8 == len(data)
    if extension == ".avif":
        return data[4:8] == b"ftyp" and data[8:12] in {b"avif", b"avis"}
    return data.startswith(b"BM") and int.from_bytes(data[2:6], "little") == len(data)


@contextmanager
def archive_lock(root, album_id):
    lock_key = hashlib.sha256(os.path.normcase(str(root)).encode("utf-8")).hexdigest()
    lock_path = Path(tempfile.gettempdir()) / f"imgur-archive-{lock_key}-{album_id}.lock"
    with lock_path.open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            raise ValueError("该图集正在归档，请等待当前任务完成。") from error
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def archive(url, root, report=lambda message: None, download=fetch):
    album, entries = read_album(url)
    root = Path(root).resolve()
    with archive_lock(root, album["id"]):
        return save_album(album, entries, root, report, download)


def read_artsee(url):
    parts = urlsplit(url.strip())
    match = re.fullmatch(r"/(?:(?:en|ja)/)?collection/([0-9]{1,12})-[\w-]+/?", parts.path)
    if parts.scheme not in {"http", "https"} or parts.netloc.lower() not in ARTSEE_HOSTS or not match:
        raise ValueError("请输入 Artsee 设定集链接。")
    source_url = "https://artsee.cc" + parts.path.rstrip("/")
    body, _ = fetch(source_url)
    title = re.search(r"<title>\s*(.*?)\s*</title>", body.decode("utf-8", errors="replace"), re.I | re.S)
    if not title:
        raise ValueError("无法读取 Artsee 设定集标题，请检查链接。")
    return match.group(1), unescape(title[1]).split(" - ArtSee", 1)[0], source_url


def import_artsee(url, source, root, report=lambda message: None):
    if not source or not Path(source).is_dir():
        raise ValueError("请选择已有的本地图片文件夹。")
    images = {}
    issues = []
    for path in sorted(Path(source).iterdir()):
        if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
            continue
        match = PAGE_NUMBER.match(path.stem)
        page = int(match[1]) if match else 0
        if not page:
            issues.append(f"无法识别页码：{path.name}")
        elif page in images:
            issues.append(f"第 {page} 页重复：{images[page].name}、{path.name}")
        else:
            images[page] = path
    if issues:
        raise ValueError("\n".join(issues))
    if not images:
        raise ValueError("所选文件夹没有支持的图片。")

    album_id, title, source_url = read_artsee(url)
    root = Path(root).resolve()
    with archive_lock(root, f"artsee-{album_id}"):
        directory = archive_directory(root, album_id, title, ".artsee-collection-id")
        if directory.resolve() == Path(source).resolve():
            raise ValueError("请选择归档目录之外的本地图片文件夹。")
        archived = {}
        for path in directory.iterdir():
            if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
                continue
            match = re.fullmatch(r"([0-9]{3,9})", path.stem)
            if not match:
                continue
            page = int(match[1])
            if page in archived:
                raise ValueError(f"归档目录已有多个第 {page} 页文件，请核对。")
            archived[page] = path

        pending = {}
        counts = dict(saved=0, existing=0, failed=0, skipped=0)
        for page, path in sorted(images.items()):
            try:
                data = path.read_bytes()
                if not image_signature(data, path.suffix.lower()):
                    raise ValueError("图片格式不匹配或文件不完整")
                previous = archived.get(page)
                if previous is None:
                    pending[page] = path
                elif previous.read_bytes() == data:
                    counts["existing"] += 1
                else:
                    issues.append(f"第 {page} 页与已归档图片不同：{path.name}")
            except (OSError, ValueError) as error:
                issues.append(f"{path.name}：{error}")
        if issues:
            raise ValueError("\n".join(issues))

        for page, path in pending.items():
            target = directory / f"{page:03}{path.suffix.lower()}"
            data = path.read_bytes()
            if not image_signature(data, path.suffix.lower()):
                raise ValueError(f"图片在导入期间发生变化：{path.name}")
            atomic_write(target, data)
            archived[page] = target
            counts["saved"] += 1
            report(f"已导入 {counts['saved']}/{len(pending)}")

        lines = [f"# {title}", "", f"来源：{source_url}", ""]
        lines.extend(f"- 第 {page} 页 · {path.name}" for page, path in sorted(archived.items()))
        atomic_write(directory / "来源.md", ("\n".join(lines) + "\n").encode("utf-8"))
        return directory, counts


def save_album(album, entries, root, report, download):
    album_id = album["id"]
    directory = archive_directory(root, album_id, album.get("title") or album_id)
    state_file = directory / ".imgur-files.json"
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.is_file() else {}
    width = max(3, len(str(len(entries))))

    def save(entry_info):
        position, entry = entry_info
        image_id = entry["hash"]
        extension = entry["ext"].lower()
        if not re.fullmatch(ALBUM_ID, image_id) or extension not in EXTENSIONS:
            return image_id, None, None, "skipped", "不支持的媒体格式"
        filename = f"{position:0{width}}_{image_id}{extension}"
        output = directory / filename
        try:
            if output.is_file():
                previous = output.read_bytes()
                digest = hashlib.sha256(previous).hexdigest()
                recorded_digest = state.get(filename)
                if image_signature(previous, extension) and (
                    recorded_digest == digest
                    or (recorded_digest is None and len(previous) == int(entry.get("size") or -1))
                ):
                    return image_id, filename, digest, "existing", ""
            data, content_type = download(f"https://i.imgur.com/{image_id}{extension}")
            if not content_type.startswith("image/") or not image_signature(data, extension):
                raise ValueError("服务器没有返回完整的目标图片")
            atomic_write(output, data)
            return image_id, filename, hashlib.sha256(data).hexdigest(), "saved", ""
        except (OSError, ValueError) as error:
            return image_id, filename, None, "failed", str(error)

    counts = dict(saved=0, existing=0, failed=0, skipped=0)
    lines = [f"# {album.get('title') or album_id}", "", f"来源：https://imgur.com/a/{album_id}", ""]
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = pool.map(save, enumerate(entries, 1))
        for position, (entry, result) in enumerate(zip(entries, results), 1):
            image_id, filename, digest, status, error = result
            counts[status] += 1
            if digest:
                state[filename] = digest
            label = f"`{filename or image_id}`"
            if error:
                label += f"（{error}）"
            lines.append(f"- {position:0{width}} · {label}")
            for field in ("title", "description"):
                if entry.get(field):
                    lines.extend(f"  {line}" for line in str(entry[field]).splitlines())
            report(f"已检查 {position}/{len(entries)}")
    atomic_write(state_file, json.dumps(state, indent=2).encode("utf-8"))
    atomic_write(directory / "来源.md", ("\n".join(lines) + "\n").encode("utf-8"))
    return directory, counts


def main():
    import queue
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    window = tk.Tk()
    window.title("图集归档")
    window.minsize(595, 260)
    panel = ttk.Frame(window, padding=16)
    panel.pack(fill="both", expand=True)
    panel.columnconfigure(1, weight=1)
    url = tk.StringVar()
    destination = tk.StringVar()
    local_source = tk.StringVar()
    status = tk.StringVar(value="Imgur 可直接下载。Artsee 请选择本地图片文件夹。")
    messages = queue.Queue()
    result_directory = None

    def choose(field):
        selected = filedialog.askdirectory(parent=window, initialdir=field.get() or str(Path.home()))
        if selected:
            field.set(selected)

    def start():
        link, folder = url.get().strip(), destination.get().strip()
        if not link or not folder or not Path(folder).is_dir():
            messagebox.showerror("输入不完整", "请输入图集链接并选择已有文件夹。", parent=window)
            return
        try:
            artsee = urlsplit(link).hostname in ARTSEE_HOSTS
        except ValueError:
            messagebox.showerror("链接无效", "请核对图集链接。", parent=window)
            return
        source = local_source.get().strip()
        if artsee and (not source or not Path(source).is_dir()):
            messagebox.showerror("缺少本地图片", "请选择已有的本地图片文件夹。", parent=window)
            return
        run.state(["disabled"])
        opened.state(["disabled"])
        status.set("正在读取图集…")

        def worker():
            try:
                def report(message):
                    messages.put(("progress", message))

                if artsee:
                    result = import_artsee(link, source, folder, report)
                else:
                    result = archive(link, folder, report)
                messages.put(("finished", result))
            except Exception as error:
                messages.put(("error", str(error)))

        threading.Thread(target=worker, daemon=True).start()

    def poll():
        nonlocal result_directory
        while not messages.empty():
            kind, payload = messages.get_nowait()
            if kind == "progress":
                status.set(payload)
                continue
            run.state(["!disabled"])
            if kind == "error":
                status.set("归档失败")
                messagebox.showerror("归档失败", payload, parent=window)
                continue
            result_directory, counts = payload
            status.set(
                f"新保存 {counts['saved']}，已存在 {counts['existing']}，"
                f"失败 {counts['failed']}，跳过 {counts['skipped']}\n{result_directory}"
            )
            opened.state(["!disabled"])
        window.after(100, poll)

    ttk.Label(panel, text="图集链接").grid(row=0, column=0, sticky="w", pady=6)
    entry = ttk.Entry(panel, textvariable=url)
    entry.grid(row=0, column=1, columnspan=2, sticky="ew", padx=(10, 0))
    entry.focus_set()
    ttk.Label(panel, text="保存位置").grid(row=1, column=0, sticky="w", pady=6)
    ttk.Entry(panel, textvariable=destination).grid(row=1, column=1, sticky="ew", padx=10)
    ttk.Button(panel, text="浏览…", command=lambda: choose(destination)).grid(row=1, column=2)
    ttk.Label(panel, text="本地图片").grid(row=2, column=0, sticky="w", pady=6)
    ttk.Entry(panel, textvariable=local_source).grid(row=2, column=1, sticky="ew", padx=10)
    ttk.Button(panel, text="浏览…", command=lambda: choose(local_source)).grid(row=2, column=2)
    run = ttk.Button(panel, text="开始归档", command=start)
    run.grid(row=3, column=1, sticky="w", padx=10, pady=10)
    opened = ttk.Button(panel, text="打开文件夹", command=lambda: os.startfile(result_directory))
    opened.grid(row=3, column=2)
    opened.state(["disabled"])
    ttk.Label(panel, textvariable=status, wraplength=540).grid(row=4, column=0, columnspan=3, sticky="w")
    window.after(100, poll)
    window.mainloop()


if __name__ == "__main__":
    main()
