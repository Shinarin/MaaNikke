import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "mfaruntime"))

import sync_release_runtime as sync


class ReleaseSyncTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "temp").mkdir(exist_ok=True)

    def _source(self, root: Path) -> Path:
        source = root / "source"
        for relative in sync.REQUIRED_SOURCE_FILES:
            path = source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"new:{relative}", encoding="utf-8")
        (source / "python" / "maanikke-runtime.json").write_text(json.dumps({
            "schema_version": 1,
            "maafw_version": "5.14.3",
            "agent_protocol": 8,
            "gui_maafw_series": "5.14",
        }), encoding="utf-8")
        return source

    def _old_target(self, root: Path) -> Path:
        target = root / "target"
        old_files = [
            "agent/old.py",
            "resource/old.txt",
            "interface.json",
            "DependencySetup_依赖库安装_win.bat",
            "python/old.txt",
            "runtimes/win-x64/native/old.txt",
            "libs/MaaAgentBinary/old.txt",
            "libs/MaaFramework.Binding.dll",
            "libs/MaaFramework.Binding.Native.dll",
        ]
        for relative in old_files:
            path = target / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"old:{relative}", encoding="utf-8")
        (target / "config").mkdir()
        (target / "config" / "config.json").write_text("user config", encoding="utf-8")
        return target

    def test_sync_preserves_config_and_creates_backup(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            source = self._source(work)
            target = self._old_target(work)
            backup = work / "backup"
            with mock.patch.object(sync, "_verify_native_version", return_value="v5.14.3"):
                summary = sync.sync_release_runtime(source, target, backup)

            self.assertEqual(summary["agent_protocol"], 8)
            self.assertEqual((target / "config" / "config.json").read_text(encoding="utf-8"), "user config")
            self.assertEqual((target / "agent" / "main.py").read_text(encoding="utf-8"), "new:agent/main.py")
            self.assertEqual((target / "interface.json").read_text(encoding="utf-8"), "new:interface.json")
            self.assertFalse((target / "agent" / "old.py").exists())
            self.assertTrue((target / "python" / "python.exe").is_file())
            self.assertEqual((backup / "agent" / "old.py").read_text(encoding="utf-8"), "old:agent/old.py")
            self.assertEqual((backup / "runtimes" / "win-x64" / "native" / "old.txt").read_text(encoding="utf-8"), "old:runtimes/win-x64/native/old.txt")
            self.assertTrue((source / "python" / "python.exe").is_file())

    def test_existing_backup_is_rejected_before_any_change(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            source = self._source(work)
            target = self._old_target(work)
            backup = work / "backup"
            backup.mkdir()
            with self.assertRaises(FileExistsError):
                sync.sync_release_runtime(source, target, backup)
            self.assertEqual((target / "interface.json").read_text(encoding="utf-8"), "old:interface.json")

    def test_backup_failure_never_touches_target(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            source = self._source(work)
            target = self._old_target(work)
            with mock.patch.object(sync, "_verify_native_version", return_value="v5.14.3"), mock.patch.object(sync, "_copy_path", side_effect=OSError("backup failed")), mock.patch.object(sync, "_replace_path") as replace:
                with self.assertRaisesRegex(OSError, "backup failed"):
                    sync.sync_release_runtime(source, target, work / "backup")

            self.assertEqual((target / "interface.json").read_text(encoding="utf-8"), "old:interface.json")
            self.assertTrue((target / "agent" / "old.py").is_file())
            self.assertTrue((target / "python" / "old.txt").is_file())
            replace.assert_not_called()

    def test_replace_failure_restores_every_touched_component(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            source = self._source(work)
            target = self._old_target(work)
            real_replace = sync._replace_path
            calls = 0

            def fail_second(source_path, destination_path):
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("injected sync failure")
                real_replace(source_path, destination_path)

            with mock.patch.object(sync, "_verify_native_version", return_value="v5.14.3"), mock.patch.object(sync, "_replace_path", side_effect=fail_second):
                with self.assertRaisesRegex(OSError, "injected sync failure"):
                    sync.sync_release_runtime(source, target, work / "backup")

            self.assertTrue((target / "agent" / "old.py").is_file())
            self.assertFalse((target / "agent" / "main.py").exists())
            self.assertTrue((target / "resource" / "old.txt").is_file())
            self.assertEqual((target / "interface.json").read_text(encoding="utf-8"), "old:interface.json")
            self.assertTrue((target / "python" / "old.txt").is_file())
            self.assertTrue((target / "runtimes" / "win-x64" / "native" / "old.txt").is_file())
            self.assertEqual((target / "config" / "config.json").read_text(encoding="utf-8"), "user config")


if __name__ == "__main__":
    unittest.main()
