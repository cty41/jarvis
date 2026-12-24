"""Windows adapter. Importable without Windows or third-party modules."""
import ctypes as c
from ctypes import wintypes as wt
from pathlib import Path
import sys
from uuid import UUID


def pictures():
    if sys.platform == "win32":
        buf = c.create_unicode_buffer(260)
        if c.windll.shell32.SHGetFolderPathW(None, 39, None, 0, buf) != 0 or not buf.value:
            raise OSError("Cannot locate Pictures. Specify --out")
        return Path(buf.value)
    return Path.home() / "Pictures"


def monitors():
    if sys.platform != "win32":
        raise OSError("Automatic detection requires Windows. Specify --width and --height")
    return _enumerate(c.WinDLL("user32", use_last_error=True))


def _enumerate(user):
    dpi = user.SetThreadDpiAwarenessContext
    dpi.argtypes = [c.c_void_p]
    dpi.restype = c.c_void_p
    previous = dpi(-4)  # Per-monitor aware v2
    if not previous:
        raise OSError("Cannot obtain physical pixels. Specify --width and --height")
    screens = []
    try:
        @getattr(c, "WINFUNCTYPE", c.CFUNCTYPE)(wt.BOOL, wt.HANDLE, wt.HDC, c.POINTER(wt.RECT), wt.LPARAM)
        def collect(handle, dc, bounds, data):
            r = bounds.contents
            screens.append((r.left, r.top, r.right - r.left, r.bottom - r.top, handle))
            return True

        if not user.EnumDisplayMonitors(None, None, collect, 0):
            raise OSError("Monitor enumeration failed. Specify --width and --height")
    finally:
        if not dpi(previous):
            raise OSError("Could not restore thread DPI context")
    if sum(s[:2] == (0, 0) for s in screens) != 1 or any(min(s[2:4]) <= 0 for s in screens):
        raise OSError("Ambiguous primary display. Specify --width and --height")
    return tuple(sorted(screens, key=lambda s: (s[:2] != (0, 0), s)))


def background():
    """IDesktopWallpaper rejects ambiguous per-monitor state via S_FALSE."""
    if sys.platform != "win32":
        raise OSError("Desktop changes require Windows")
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop") as key:
        if winreg.QueryValueEx(key, "WallpaperStyle")[0] == "22":
            raise OSError("Spanned desktop is unsupported")
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                        r"Software\Microsoft\Windows\CurrentVersion\Explorer\Wallpapers") as key:
        if winreg.QueryValueEx(key, "BackgroundType")[0] != 0:
            raise OSError("Only static picture backgrounds are supported")
    ole = c.windll.ole32
    if ole.CoInitializeEx(None, 2) < 0:
        raise OSError("Could not initialize desktop inspection")
    ptr = c.c_void_p()
    try:
        clsid = UUID("C2CF3110-460E-4FC1-B9D0-8A1C0C9CC4BD").bytes_le
        iid = UUID("B92B56A9-8B55-4E14-9A89-0199BBB6F93B").bytes_le
        if ole.CoCreateInstance(clsid, None, 23, iid, c.byref(ptr)) != 0:
            raise OSError("Desktop inspection unavailable")
        table = c.cast(ptr, c.POINTER(c.POINTER(c.c_void_p))).contents

        def method(slot, *types):
            return c.WINFUNCTYPE(c.c_long, c.c_void_p, *types)(table[slot])

        try:
            status = wt.DWORD()
            # GetStatus: DSS_ENABLED alone does not imply a configured slideshow.
            if method(17, c.POINTER(wt.DWORD))(ptr, c.byref(status)) != 0 or status.value not in (0, 1):
                raise OSError(f"Not a verified static desktop (status {status.value})")
            value = c.c_wchar_p()
            try:
                result = method(4, c.c_wchar_p, c.POINTER(c.c_wchar_p))(ptr, None, c.byref(value))
                if result != 0 or not value.value:
                    raise OSError("No shared static wallpaper")
                return Path(value.value)
            finally:
                if value:
                    ole.CoTaskMemFree(value)
        finally:
            method(2)(ptr)
    finally:
        ole.CoUninitialize()


def set_background(path):
    if sys.platform != "win32":
        raise OSError("Desktop changes require Windows")
    if not c.windll.user32.SystemParametersInfoW(20, 0, str(path), 3):
        raise OSError("Windows rejected the wallpaper change")


def apply(path, size, original):
    """Change a single shared wallpaper. Roll back only a verified owned change."""
    if not original or any(screen[2:4] != size for screen in original):
        raise OSError("Application requires matching Windows displays and image size")
    old = background()
    if not old.is_absolute() or not old.is_file():
        raise OSError("Original background is unavailable")
    from PIL import Image
    def original_version():
        info = old.stat()
        return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns

    before = original_version()
    try:
        with Image.open(old) as image:
            image.load()
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise OSError("Cannot decode original wallpaper for recovery") from exc
    if original_version() != before:
        raise OSError("Original wallpaper changed during inspection")
    if monitors() != original or background() != old:
        raise OSError("Display or wallpaper changed before application")
    try:
        set_background(path)
        if background() != path:
            raise OSError("Wallpaper read-back mismatch")
        if monitors() != original:
            raise OSError("Display changed during application")
    except OSError as error:
        recovery = "not attempted (state changed or unavailable)"
        try:
            if background() == path and original_version() == before and monitors() == original:
                set_background(old)
                recovery = "verified" if background() == old else "unverified"
        except OSError as exc:
            recovery = f"unverified ({exc})"
        raise OSError(f"{error}. Restoration: {recovery}") from error
