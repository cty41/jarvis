import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PIL import Image

import windows_desktop as win


class DesktopTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.old = Path(temp.name) / "old.png"
        Image.new("RGB", (2, 2)).save(self.old)
        self.new = self.old.with_name("new.png")
        self.size = (2560, 1440)
        self.screens = ((0, 0, *self.size, 1), (-2560, 0, *self.size, 2))
        self.read = self.enterContext(patch.object(win, "background", return_value=self.old))
        self.write = self.enterContext(patch.object(win, "set_background"))
        self.detect = self.enterContext(patch.object(win, "monitors", return_value=self.screens))

    def apply(self):
        win.apply(self.new, self.size, self.screens)

    def test_verified_same_size(self):
        self.read.side_effect = [self.old, self.old, self.new]
        self.apply()
        self.write.assert_called_once_with(self.new)

    def test_corrupt_original_prevents_write(self):
        self.old.write_bytes(b"not a picture")
        with self.assertRaisesRegex(OSError, "Cannot decode original"):
            self.apply()
        self.write.assert_not_called()

    def test_no_write_when_ambiguous(self):
        for value in (OSError("slideshow"), OSError("per-monitor"), self.new):
            self.read.side_effect = [value]
            with self.assertRaises(OSError):
                self.apply()
        self.read.side_effect = None
        self.detect.return_value = ()
        with self.assertRaises(OSError):
            self.apply()
        self.write.assert_not_called()

    def test_concurrent_change_is_preserved(self):
        other = self.old.with_name("other.png")
        self.read.side_effect = [self.old, self.old, other, other]
        with self.assertRaisesRegex(OSError, "not attempted"):
            self.apply()
        self.write.assert_called_once_with(self.new)

    def test_restore_only_owned_change(self):
        for last, expected in [(self.old, "verified"), (self.new, "unverified")]:
            self.read.side_effect = [self.old, self.old, self.new, last]
            self.write.side_effect = [OSError("partial write"), None]
            with self.assertRaisesRegex(OSError, "Restoration: " + expected):
                self.apply()
            self.assertEqual(self.write.call_args.args, (self.old,))

    def test_restore_error_reported(self):
        self.read.side_effect = [self.old, self.old, self.new]
        self.write.side_effect = [OSError("partial write"), OSError("restore failed")]
        with self.assertRaisesRegex(OSError, "restore failed"):
            self.apply()


class PlatformTests(unittest.TestCase):
    def test_dpi_context_and_negative_origin(self):
        user = Mock()
        dpi = user.SetThreadDpiAwarenessContext
        dpi.return_value = 9

        def enumerate_screens(dc, clip, callback, data):
            w, h = (2560, 1440) if dpi.call_args.args == (-4,) else (1707, 960)
            for handle, x in [(2, -w), (1, 0)]:
                callback(handle, None, win.c.pointer(win.wt.RECT(x, 0, x + w, h)), 0)
            return True

        user.EnumDisplayMonitors.side_effect = enumerate_screens
        self.assertEqual(win._enumerate(user)[0], (0, 0, 2560, 1440, 1))
        dpi.assert_called_with(9)
        user.EnumDisplayMonitors.side_effect = OSError("enumeration failure")
        with self.assertRaises(OSError):
            win._enumerate(user)
        dpi.assert_called_with(9)

    def test_non_windows(self):
        with patch.object(sys, "platform", "linux"):
            for func in (win.monitors, win.background):
                with self.assertRaises(OSError):
                    func()
