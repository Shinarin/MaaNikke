import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pyruntime"))

import build_python_runtime as builder
from build_python_runtime import (
    load_lock,
    prune_agent_binaries,
    prune_site_packages,
    verify_sha256,
    write_pth_file,
    safe_extract,
)


class BuildRuntimeTests(unittest.TestCase):
    def test_pth_retains_stdlib_zip_and_local_site_packages(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            home = Path(tmp)
            write_pth_file(home, "3.14.7")
            lines = (home / "python314._pth").read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines, ["python314.zip", ".", r"Lib\site-packages", "#import site"])

    def test_safe_extract_rejects_parent_traversal(self):
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as zf:
            zf.writestr("../escape.txt", "bad")
        archive.seek(0)
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            dest = Path(tmp) / "dest"
            with self.assertRaises(ValueError):
                with zipfile.ZipFile(archive) as zf:
                    safe_extract(zf, dest)
            self.assertFalse((Path(tmp) / "escape.txt").exists())

    def test_prune_preserves_native_libraries_and_distribution_metadata(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            site = Path(tmp)
            (site / "numpy" / "_core" / "tests").mkdir(parents=True)
            (site / "numpy" / "_core" / "tests" / "test_fake.py").write_text("pass")
            (site / "numpy.libs").mkdir()
            (site / "numpy.libs" / "libopenblas.dll").write_bytes(b"dll")
            (site / "numpy-2.5.3.dist-info").mkdir()
            (site / "numpy-2.5.3.dist-info" / "METADATA").write_text("Name: numpy")
            (site / "PIL" / "__pycache__").mkdir(parents=True)
            (site / "PIL" / "__pycache__" / "Image.pyc").write_bytes(b"pyc")
            (site / "PIL" / "Image.py").write_text("# module")
            (site / "stale.pyc").write_bytes(b"pyc")

            prune_site_packages(site)

            self.assertFalse((site / "numpy" / "_core" / "tests").exists())
            self.assertFalse((site / "PIL" / "__pycache__").exists())
            self.assertFalse((site / "stale.pyc").exists())
            self.assertTrue((site / "numpy.libs" / "libopenblas.dll").is_file())
            self.assertTrue((site / "numpy-2.5.3.dist-info" / "METADATA").is_file())

    def test_agent_binary_pruning_keeps_the_three_required_dlls(self):
        required = ["MaaAgentServer.dll", "MaaUtils.dll", "opencv_world4_maa.dll"]
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            site = Path(tmp)
            bin_dir = site / "maa" / "bin"
            bin_dir.mkdir(parents=True)
            for name in required + ["MaaFramework.dll", "MaaAgentClient.dll"]:
                (bin_dir / name).write_bytes(name.encode())

            prune_agent_binaries(site, required)

            self.assertEqual(sorted(p.name for p in bin_dir.iterdir() if p.is_file()), sorted(required))

    def test_agent_binary_pruning_recreates_empty_plugin_directory(self):
        required = ["MaaAgentServer.dll", "MaaUtils.dll", "opencv_world4_maa.dll"]
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            site = Path(tmp)
            bin_dir = site / "maa" / "bin"
            (bin_dir / "plugins").mkdir(parents=True)
            for name in required:
                (bin_dir / name).write_bytes(b"dll")
            (bin_dir / "plugins" / "MaaPluginDemo.dll").write_bytes(b"plugin")

            prune_agent_binaries(site, required)

            self.assertTrue((bin_dir / "plugins").is_dir())
            self.assertEqual(list((bin_dir / "plugins").iterdir()), [])

    @staticmethod
    def _protocol_9_lock():
        lock = json.loads((ROOT / "tools" / "pyruntime" / "runtime-lock.json").read_text(encoding="utf-8"))
        lock.update(agent_protocol=9, gui_maafw_series="6.0")
        lock["wheels"][0].update(
            version="6.0.0",
            filename="maafw-6.0.0-py3-none-win_amd64.whl",
            sha256="47c2665fb2e643020eaedbe0e7794dccbafc8041584696a4f226eb93cf87b3ae",
        )
        return lock

    def test_lock_accepts_protocol_9_baseline(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            path = Path(tmp) / "lock.json"
            path.write_text(json.dumps(self._protocol_9_lock()), encoding="utf-8")
            loaded = load_lock(path)
            self.assertEqual(loaded["agent_protocol"], 9)
            self.assertEqual(loaded["wheels"][0]["version"], "6.0.0")

    def test_lock_rejects_protocol_8_and_wrong_maafw_baseline(self):
        for label, mutate in (
            ("protocol", lambda lock: lock.update(agent_protocol=8)),
            ("gui", lambda lock: lock.update(gui_maafw_series="5.14")),
            ("maafw", lambda lock: lock["wheels"][0].update(version="5.16.1")),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
                lock = self._protocol_9_lock()
                mutate(lock)
                path = Path(tmp) / "lock.json"
                path.write_text(json.dumps(lock), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "基线"):
                    load_lock(path)

    def test_manifest_baseline_is_semantic_not_lock_byte_hash(self):
        lock = self._protocol_9_lock()
        manifest = {
            "schema_version": 1,
            "python_version": lock["python"]["version"],
            "maafw_version": "6.0.0",
            "agent_protocol": 9,
            "gui_maafw_series": "6.0",
            "dependencies": {"numpy": "2.5.3", "Pillow": "12.3.0", "StrEnum": "0.4.15"},
            "lock_sha256": "different-line-endings-or-formatting",
        }
        builder._validate_manifest_baseline(manifest, lock)

    def test_manifest_baseline_rejects_protocol_8_and_wrong_dependencies(self):
        lock = self._protocol_9_lock()
        base = {
            "schema_version": 1,
            "python_version": lock["python"]["version"],
            "maafw_version": "5.14.3",
            "agent_protocol": 8,
            "gui_maafw_series": "5.14",
            "dependencies": {"numpy": "2.5.3", "Pillow": "12.3.0", "StrEnum": "0.4.15"},
        }
        with self.assertRaisesRegex(ValueError, "基线"):
            builder._validate_manifest_baseline(base, lock)
        base.update(maafw_version="6.0.0", agent_protocol=9, gui_maafw_series="6.0")
        base["dependencies"]["numpy"] = "0.0.0"
        with self.assertRaisesRegex(ValueError, "基线"):
            builder._validate_manifest_baseline(base, lock)

    def test_lock_and_download_reject_artifact_filename_escape(self):
        for filename in ("../escape.whl", "sub/../../escape.whl", "/tmp/escape.whl", "..\\escape.whl", "C:\\escape.whl"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
                lock = self._protocol_9_lock()
                lock["wheels"][0]["filename"] = filename
                path = Path(tmp) / "lock.json"
                path.write_text(json.dumps(lock), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_lock(path)
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            with self.assertRaises(ValueError):
                builder._download(
                    {"filename": "../outside.whl", "url": "https://example.invalid", "sha256": "0" * 64},
                    Path(tmp) / "cache",
                    offline=True,
                )

    def test_sha256_verification_rejects_corrupt_cache(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            artifact = Path(tmp) / "artifact.zip"
            artifact.write_bytes(b"expected bytes")
            verify_sha256(artifact, hashlib.sha256(b"expected bytes").hexdigest())
            with self.assertRaises(ValueError):
                verify_sha256(artifact, "0" * 64)


if __name__ == "__main__":
    unittest.main()
