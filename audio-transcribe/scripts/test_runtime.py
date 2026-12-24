import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import runtime


class Settings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "中文 path.json"
        mock = patch.object(runtime, "config_path", return_value=self.path)
        mock.start()
        self.addCleanup(mock.stop)

    def test_priority(self):
        self.assertEqual(runtime.resolve()[0], "medium")
        self.path.write_text('{"model":"small","ffmpeg":"missing/binary"}')
        self.assertEqual(runtime.resolve(), ("small", "missing/binary"))
        self.assertEqual(runtime.resolve("medium", "other")[0], "medium")

    def test_invalid(self):
        self.path.write_text('{"model":"x"}')
        with self.assertRaises(ValueError):
            runtime.resolve()

    def test_decode_failure(self):
        with patch("runtime.subprocess.run") as run:
            run.return_value.stdout = b""
            with self.assertRaises(ValueError):
                runtime.decode_probe("ffmpeg")

    def test_preserve_settings(self):
        runtime.save_settings(model="small")
        runtime.save_settings(ffmpeg="missing/path")
        self.assertEqual(runtime.resolve(), ("small", "missing/path"))

    def test_download_requires_permission_space_and_reload(self):
        with patch("runtime.load_model", side_effect=OSError("missing")) as load:
            for allow, space in [(False, 100), (True, 0)]:
                with self.assertRaises(RuntimeError):
                    runtime.prepare_model("small", allow, space, 50)
            self.assertEqual(load.call_count, 2)
        with patch("runtime.load_model", side_effect=[ValueError(), None]), patch("runtime.subprocess.run") as reload:
            runtime.prepare_model("small", True, 100, 50)
            self.assertIn("--reload", reload.call_args.args[0])

    def test_cached_never_downloads(self):
        with patch("runtime.load_model") as load:
            runtime.prepare_model("medium", True, 0, 100)
            load.assert_called_once_with("medium")

    def test_repair_requires_a_failed_load_and_forces_only_selected_model(self):
        with patch("runtime.load_model", side_effect=Exception("bad tokenizer")), \
             patch("runtime.refresh_model") as refresh, patch("runtime.subprocess.run") as reload:
            with self.assertRaises(RuntimeError):
                runtime.prepare_model("small", False, 100, 50)
            refresh.assert_not_called()
            runtime.prepare_model("small", False, 100, 50, repair=True)
            refresh.assert_called_once_with("small")
            self.assertTrue(reload.call_args.kwargs["check"])
        with patch("runtime.load_model"), patch("runtime.refresh_model") as refresh:
            runtime.prepare_model("small", False, 100, 50, repair=True)
            refresh.assert_not_called()

    def test_incomplete_snapshot_cannot_pass_or_fetch_tokenizer(self):
        import sys
        from unittest.mock import Mock
        package = Mock()
        package.utils.download_model.return_value = str(self.path.parent)
        for name in ("model.bin", "config.json", "tokenizer.json"):
            (self.path.parent / name).touch()
        with patch.dict(sys.modules, {"faster_whisper": package, "faster_whisper.utils": package.utils}):
            with self.assertRaisesRegex(RuntimeError, "Empty model"):
                runtime.prepare_model("small", False, 100, 50)
            package.utils.download_model.assert_called_once_with("small", local_files_only=True)
            package.WhisperModel.assert_not_called()
