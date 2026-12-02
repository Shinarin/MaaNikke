import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "mfaruntime"))

import update_mfa_runtime as updater


class MfaRuntimeUpdateTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "temp").mkdir(exist_ok=True)

    def _lock(self):
        return json.loads((ROOT / "tools" / "mfaruntime" / "runtime-lock.json").read_text(encoding="utf-8"))

    def _write_lock(self, directory: Path, lock: dict) -> Path:
        path = directory / "lock.json"
        path.write_text(json.dumps(lock), encoding="utf-8")
        return path

    def _fake_archive(self, directory: Path, lock: dict) -> Path:
        archive = directory / lock["artifact"]["filename"]
        with zipfile.ZipFile(archive, "w") as zf:
            for required in lock["required_files"]:
                zf.writestr(required, f"new:{required}")
            zf.writestr("runtimes/win-x64/native/extra.dll", "new native")
            zf.writestr("unrelated/never-extract.txt", "sentinel")
        lock["artifact"]["sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
        return archive

    def test_lock_rejects_wrong_baseline_and_component_destination(self):
        for label, mutate in (
            ("protocol", lambda lock: lock.update(agent_protocol=7)),
            ("mfaa", lambda lock: lock.update(mfaa_version="2.16.2")),
            ("maafw", lambda lock: lock.update(maafw_version="5.16.1")),
            ("destination", lambda lock: lock["components"][0].update(destination="../outside")),
            ("unlisted-component", lambda lock: lock["components"].append({"source": "MaaNikke.exe", "destination": "MaaNikke.exe", "type": "file"})),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
                lock = self._lock()
                mutate(lock)
                with self.assertRaises(ValueError):
                    updater.load_lock(self._write_lock(Path(tmp), lock))

    def test_offline_cache_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            artifact = Path(tmp) / "artifact.zip"
            artifact.write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                updater._download({"filename": artifact.name, "url": "https://example.invalid", "sha256": "0" * 64}, Path(tmp), offline=True)

    def test_extract_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            lock = self._lock()
            archive = work / "bad.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("runtimes/win-x64/native/../../escape.txt", "bad")
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                updater._extract_components(archive, work / "staging", lock["components"])
            self.assertFalse((work / "escape.txt").exists())

    def test_update_preserves_unrelated_files_and_creates_backup(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            target = work / "target"
            cache = work / "cache"
            cache.mkdir(parents=True)
            lock = self._lock()
            archive = self._fake_archive(cache, lock)
            lock_path = self._write_lock(work, lock)
            (target / "config").mkdir(parents=True)
            (target / "config" / "config.json").write_text("user config", encoding="utf-8")
            (target / "runtimes" / "win-x64" / "native").mkdir(parents=True)
            (target / "runtimes" / "win-x64" / "native" / "old.txt").write_text("old native", encoding="utf-8")
            (target / "libs").mkdir()
            (target / "libs" / "Other.dll").write_bytes(b"other")
            backup = work / "backup"

            with mock.patch.object(updater, "_verify_native_version"):
                summary = updater.update_mfa_runtime(lock_path, target, cache, offline=True, backup_dir=backup)

            self.assertEqual(summary["maafw_version"], "5.14.3")
            self.assertEqual(summary["agent_protocol"], 8)
            self.assertEqual((target / "config" / "config.json").read_text(encoding="utf-8"), "user config")
            self.assertEqual((target / "libs" / "Other.dll").read_bytes(), b"other")
            self.assertFalse((target / "runtimes" / "win-x64" / "native" / "old.txt").exists())
            self.assertTrue((target / "runtimes" / "win-x64" / "native" / "MaaFramework.dll").is_file())
            self.assertTrue((target / "libs" / "MaaAgentBinary" / "maatouch" / "universal" / "maatouch").is_file())
            self.assertEqual((backup / "runtimes" / "win-x64" / "native" / "old.txt").read_text(encoding="utf-8"), "old native")
            self.assertFalse((target / "unrelated" / "never-extract.txt").exists())
            self.assertTrue(archive.is_file())

    def test_update_rolls_back_all_components_on_failure(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            target = work / "target"
            cache = work / "cache"
            cache.mkdir(parents=True)
            lock = self._lock()
            self._fake_archive(cache, lock)
            lock_path = self._write_lock(work, lock)
            native = target / "runtimes" / "win-x64" / "native"
            agent = target / "libs" / "MaaAgentBinary"
            native.mkdir(parents=True)
            agent.mkdir(parents=True)
            (native / "old.txt").write_text("old native", encoding="utf-8")
            (agent / "old.txt").write_text("old agent", encoding="utf-8")
            real_replace = updater._replace_path
            calls = 0

            def fail_second(source, destination):
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("injected replacement failure")
                real_replace(source, destination)

            with mock.patch.object(updater, "_verify_native_version"), mock.patch.object(updater, "_replace_path", side_effect=fail_second):
                with self.assertRaisesRegex(OSError, "injected"):
                    updater.update_mfa_runtime(lock_path, target, cache, offline=True, backup_dir=work / "backup")

            self.assertEqual((native / "old.txt").read_text(encoding="utf-8"), "old native")
            self.assertEqual((agent / "old.txt").read_text(encoding="utf-8"), "old agent")
            self.assertFalse((native / "MaaFramework.dll").exists())

    def test_backup_failure_never_touches_existing_components(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            target = work / "target"
            cache = work / "cache"
            cache.mkdir(parents=True)
            lock = self._lock()
            self._fake_archive(cache, lock)
            lock_path = self._write_lock(work, lock)
            native = target / "runtimes" / "win-x64" / "native"
            native.mkdir(parents=True)
            (native / "old.txt").write_text("old native", encoding="utf-8")

            with mock.patch.object(updater, "_verify_native_version"), mock.patch.object(updater, "_copy_path", side_effect=OSError("backup failed")), mock.patch.object(updater, "_replace_path") as replace:
                with self.assertRaisesRegex(OSError, "backup failed"):
                    updater.update_mfa_runtime(lock_path, target, cache, offline=True, backup_dir=work / "backup")

            self.assertEqual((native / "old.txt").read_text(encoding="utf-8"), "old native")
            replace.assert_not_called()

    def test_rollback_continues_after_component_restore_failure(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            target = work / "target"
            cache = work / "cache"
            cache.mkdir(parents=True)
            lock = self._lock()
            self._fake_archive(cache, lock)
            lock_path = self._write_lock(work, lock)
            native = target / "runtimes" / "win-x64" / "native"
            agent = target / "libs" / "MaaAgentBinary"
            native.mkdir(parents=True)
            agent.mkdir(parents=True)
            (native / "old.txt").write_text("old native", encoding="utf-8")
            (agent / "old.txt").write_text("old agent", encoding="utf-8")
            real_remove = updater._remove_path

            def fail_agent_remove(path):
                if Path(path).name == "MaaAgentBinary":
                    raise OSError("persistent agent lock")
                real_remove(path)

            with mock.patch.object(updater, "_verify_native_version"), mock.patch.object(updater, "_remove_path", side_effect=fail_agent_remove):
                with self.assertRaises(RuntimeError):
                    updater.update_mfa_runtime(lock_path, target, cache, offline=True, backup_dir=work / "backup")

            self.assertEqual((native / "old.txt").read_text(encoding="utf-8"), "old native")
            self.assertEqual((agent / "old.txt").read_text(encoding="utf-8"), "old agent")
            self.assertFalse((native / "MaaFramework.dll").exists())


if __name__ == "__main__":
    unittest.main()
