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
        lock = json.loads((ROOT / "tools" / "mfaruntime" / "runtime-lock.json").read_text(encoding="utf-8"))
        lock.update(mfaa_version="2.17.1", maafw_version="6.0.0", agent_protocol=9)
        lock["artifact"].update(
            filename="MFAAvalonia-v2.17.1-win-x64.zip",
            url="https://github.com/MaaXYZ/MFAAvalonia/releases/download/v2.17.1/MFAAvalonia-v2.17.1-win-x64.zip",
            sha256="825a414a4b2288af31ac513e6cde7532657ec57d063559de302a414b7c428d70",
        )
        lock["components"] = [
            {"source": "runtimes/win-x64/native", "destination": "runtimes/win-x64/native", "type": "directory"},
            {"source": "libs", "destination": "libs", "type": "directory"},
            {"source": "plugins/win-x64", "destination": "plugins/win-x64", "type": "directory"},
            {"source": "MFAAvalonia.exe", "destination": "MaaNikke.exe", "type": "file"},
            {"source": "MFAAvalonia.dll", "destination": "MFAAvalonia.dll", "type": "file"},
            {"source": "MFAAvalonia.deps.json", "destination": "MFAAvalonia.deps.json", "type": "file"},
            {"source": "MFAAvalonia.runtimeconfig.json", "destination": "MFAAvalonia.runtimeconfig.json", "type": "file"},
            {"source": "libloader.dll", "destination": "libloader.dll", "type": "file"},
        ]
        lock["required_files"] = [
            "runtimes/win-x64/native/MaaFramework.dll",
            "runtimes/win-x64/native/MaaAgentClient.dll",
            "runtimes/win-x64/native/MaaAgentServer.dll",
            "runtimes/win-x64/native/MaaUtils.dll",
            "libs/MaaAgentBinary/maatouch/universal/maatouch",
            "libs/MaaFramework.Binding.dll",
            "libs/MaaFramework.Binding.Native.dll",
            "plugins/win-x64/MaaPluginDemo.dll",
            "MaaNikke.exe",
            "MFAAvalonia.dll",
            "MFAAvalonia.deps.json",
            "MFAAvalonia.runtimeconfig.json",
            "libloader.dll",
        ]
        return lock

    def _write_lock(self, directory: Path, lock: dict) -> Path:
        path = directory / "lock.json"
        path.write_text(json.dumps(lock), encoding="utf-8")
        return path

    def _fake_archive(self, directory: Path, lock: dict) -> Path:
        archive = directory / lock["artifact"]["filename"]
        with zipfile.ZipFile(archive, "w") as zf:
            for required in lock["required_files"]:
                source = "MFAAvalonia.exe" if required == "MaaNikke.exe" else required
                zf.writestr(source, f"new:{required}")
            zf.writestr("runtimes/win-x64/native/extra.dll", "new native")
            zf.writestr("unrelated/never-extract.txt", "sentinel")
        lock["artifact"]["sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
        return archive

    def test_lock_rejects_wrong_baseline_and_component_destination(self):
        for label, mutate in (
            ("protocol", lambda lock: lock.update(agent_protocol=8)),
            ("mfaa", lambda lock: lock.update(mfaa_version="2.16.6")),
            ("maafw", lambda lock: lock.update(maafw_version="5.16.1")),
            ("destination", lambda lock: lock["components"][0].update(destination="../outside")),
            ("unlisted-component", lambda lock: lock["components"].append({"source": "appsettings.json", "destination": "appsettings.json", "type": "file"})),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
                lock = self._lock()
                mutate(lock)
                with self.assertRaises(ValueError):
                    updater.load_lock(self._write_lock(Path(tmp), lock))

    def test_lock_and_download_reject_artifact_filename_escape(self):
        for filename in ("../escape.zip", "sub/../../escape.zip", "/tmp/escape.zip", "..\\escape.zip", "C:\\escape.zip"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
                lock = self._lock()
                lock["artifact"]["filename"] = filename
                with self.assertRaises(ValueError):
                    updater.load_lock(self._write_lock(Path(tmp), lock))
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            with self.assertRaises(ValueError):
                updater._download(
                    {"filename": "../outside.zip", "url": "https://example.invalid", "sha256": "0" * 64},
                    Path(tmp) / "cache",
                    offline=True,
                )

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

    def test_update_replaces_official_libs_and_preserves_unrelated_files(self):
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
            (target / "libs" / "Other.dll").write_bytes(b"stale official runtime")
            (target / "Other.dll").write_bytes(b"other")
            backup = work / "backup"

            with mock.patch.object(updater, "_verify_native_version"):
                summary = updater.update_mfa_runtime(lock_path, target, cache, offline=True, backup_dir=backup)

            self.assertEqual(summary["mfaa_version"], "2.17.1")
            self.assertEqual(summary["maafw_version"], "6.0.0")
            self.assertEqual(summary["agent_protocol"], 9)
            self.assertEqual((target / "config" / "config.json").read_text(encoding="utf-8"), "user config")
            self.assertEqual((target / "Other.dll").read_bytes(), b"other")
            self.assertFalse((target / "libs" / "Other.dll").exists())
            self.assertFalse((target / "runtimes" / "win-x64" / "native" / "old.txt").exists())
            self.assertTrue((target / "runtimes" / "win-x64" / "native" / "MaaFramework.dll").is_file())
            self.assertTrue((target / "libs" / "MaaAgentBinary" / "maatouch" / "universal" / "maatouch").is_file())
            self.assertTrue((target / "plugins" / "win-x64" / "MaaPluginDemo.dll").is_file())
            for name in ("MaaNikke.exe", "MFAAvalonia.dll", "MFAAvalonia.deps.json", "MFAAvalonia.runtimeconfig.json", "libloader.dll"):
                self.assertTrue((target / name).is_file(), name)
            self.assertEqual((backup / "runtimes" / "win-x64" / "native" / "old.txt").read_text(encoding="utf-8"), "old native")
            self.assertEqual((backup / "libs" / "Other.dll").read_bytes(), b"stale official runtime")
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

    def test_running_process_is_rejected_before_any_change(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            target = Path(tmp) / "target"
            completed = mock.Mock(returncode=0, stdout=str(target / "MaaNikke.exe") + "\n", stderr="")
            with mock.patch("subprocess.run", return_value=completed):
                with self.assertRaisesRegex(RuntimeError, "正在运行"):
                    updater._assert_no_running_processes(target)

    def test_rollback_restores_files_after_partial_delete_failure(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            work = Path(tmp)
            target = work / "target"
            cache = work / "cache"
            cache.mkdir(parents=True)
            lock = self._lock()
            self._fake_archive(cache, lock)
            lock_path = self._write_lock(work, lock)
            native = target / "runtimes" / "win-x64" / "native"
            libs = target / "libs"
            agent = libs / "MaaAgentBinary"
            native.mkdir(parents=True)
            agent.mkdir(parents=True)
            (native / "old.txt").write_text("old native", encoding="utf-8")
            (libs / "stale.txt").write_text("old stale", encoding="utf-8")
            (agent / "old.txt").write_text("old agent", encoding="utf-8")
            real_remove = updater._remove_path

            def fail_libs_remove(path):
                if Path(path).name == "libs":
                    for child in Path(path).rglob("*"):
                        if child.is_file():
                            child.unlink()
                    raise OSError("persistent libs lock")
                real_remove(path)

            with mock.patch.object(updater, "_verify_native_version"), mock.patch.object(updater, "_remove_path", side_effect=fail_libs_remove):
                with self.assertRaises(RuntimeError):
                    updater.update_mfa_runtime(lock_path, target, cache, offline=True, backup_dir=work / "backup")

            self.assertEqual((native / "old.txt").read_text(encoding="utf-8"), "old native")
            self.assertEqual((libs / "stale.txt").read_text(encoding="utf-8"), "old stale")
            self.assertEqual((agent / "old.txt").read_text(encoding="utf-8"), "old agent")
            self.assertFalse((native / "MaaFramework.dll").exists())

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
                if Path(path).name == "libs":
                    raise OSError("persistent libs lock")
                real_remove(path)

            with mock.patch.object(updater, "_verify_native_version"), mock.patch.object(updater, "_remove_path", side_effect=fail_agent_remove):
                with self.assertRaises(RuntimeError):
                    updater.update_mfa_runtime(lock_path, target, cache, offline=True, backup_dir=work / "backup")

            self.assertEqual((native / "old.txt").read_text(encoding="utf-8"), "old native")
            self.assertEqual((agent / "old.txt").read_text(encoding="utf-8"), "old agent")
            self.assertFalse((native / "MaaFramework.dll").exists())


if __name__ == "__main__":
    unittest.main()
