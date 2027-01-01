import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]


def _load_main():
    previous_cwd = os.getcwd()
    spec = importlib.util.spec_from_file_location("maanikke_main_under_test", ROOT / "agent" / "main.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    finally:
        os.chdir(previous_cwd)
    return module


class AgentBootstrapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = _load_main()

    def test_external_protocol_9_versions_remain_compatible(self):
        for version in ("6.0.0", "v6.0.0", "6.0.1"):
            with self.subTest(version=version):
                self.assertTrue(self.main._check_installed_version(version)[0])

    def test_external_protocol_8_and_unknown_versions_fail_before_handshake(self):
        for version in ("5.13.0", "5.14.3", "5.16.1", "6.1.0", "not-a-version"):
            with self.subTest(version=version):
                self.assertFalse(self.main._check_installed_version(version)[0])

    def test_embedded_version_must_match_the_generated_manifest(self):
        check = getattr(self.main, "_check_embedded_version", None)
        self.assertIsNotNone(check)
        self.assertTrue(check("6.0.0", "6.0.0"))
        self.assertTrue(check("v6.0.0", "6.0.0"))
        for version in ("5.14.3", "5.16.1", "6.0.1", "not-a-version", ""):
            with self.subTest(version=version):
                self.assertFalse(check(version, "6.0.0"))

    def test_install_output_version_check_accepts_upstream_v_prefix(self):
        check = getattr(self.main, "_install_output_matches", None)
        self.assertIsNotNone(check)
        self.assertTrue(check("v6.0.0\n", "6.0.0"))
        self.assertTrue(check("6.0.0", "6.0.0"))
        self.assertFalse(check("v5.16.1", "6.0.0"))

    def test_binary_override_is_cleared_before_maa_import(self):
        with mock.patch.dict(self.main.os.environ, {"MAAFW_BINARY_PATH": "old-native"}, clear=False):
            self.main._clear_maafw_binary_override()
            self.assertNotIn("MAAFW_BINARY_PATH", self.main.os.environ)

    def test_auto_install_is_external_only_and_explicitly_opt_in(self):
        check = getattr(self.main, "_auto_install_allowed", None)
        self.assertIsNotNone(check)
        self.assertFalse(check(embedded=False, environ={}))
        self.assertFalse(check(embedded=True, environ={}))
        self.assertTrue(check(embedded=False, environ={"MAANIKKE_ALLOW_AUTO_INSTALL": "1"}))
        self.assertFalse(check(embedded=True, environ={"MAANIKKE_ALLOW_AUTO_INSTALL": "1"}))

    def _write_embedded_manifest(self, directory: Path, protocol: int) -> None:
        python_version = ".".join(str(part) for part in self.main.sys.version_info[:3])
        (directory / "maanikke-runtime.json").write_text(json.dumps({
            "schema_version": 1,
            "python_version": python_version,
            "maafw_version": "6.0.0" if protocol == 9 else "5.14.3",
            "agent_protocol": protocol,
            "gui_maafw_series": "6.0" if protocol == 9 else "5.14",
            "dependencies": {"numpy": "2.5.3", "Pillow": "12.3.0", "StrEnum": "0.4.15"},
        }), encoding="utf-8")

    def test_embedded_manifest_accepts_protocol_9_baseline(self):
        old_home = self.main._EMBEDDED_PYTHON_HOME
        old_embedded = self.main._IS_EMBEDDED_RUNTIME
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            self._write_embedded_manifest(Path(tmp), protocol=9)
            self.main._EMBEDDED_PYTHON_HOME = tmp
            self.main._IS_EMBEDDED_RUNTIME = True
            try:
                manifest = self.main._load_embedded_manifest()
                self.assertEqual(manifest["maafw_version"], "6.0.0")
                self.assertEqual(manifest["agent_protocol"], 9)
            finally:
                self.main._EMBEDDED_PYTHON_HOME = old_home
                self.main._IS_EMBEDDED_RUNTIME = old_embedded

    def test_embedded_manifest_rejects_protocol_8_baseline(self):
        old_home = self.main._EMBEDDED_PYTHON_HOME
        old_embedded = self.main._IS_EMBEDDED_RUNTIME
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            self._write_embedded_manifest(Path(tmp), protocol=8)
            self.main._EMBEDDED_PYTHON_HOME = tmp
            self.main._IS_EMBEDDED_RUNTIME = True
            try:
                with self.assertRaisesRegex(ValueError, "基线"):
                    self.main._load_embedded_manifest()
            finally:
                self.main._EMBEDDED_PYTHON_HOME = old_home
                self.main._IS_EMBEDDED_RUNTIME = old_embedded

    def test_incomplete_embedded_manifest_has_a_controlled_error(self):
        old_home = self.main._EMBEDDED_PYTHON_HOME
        old_embedded = self.main._IS_EMBEDDED_RUNTIME
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            manifest = Path(tmp) / "maanikke-runtime.json"
            manifest.write_text(json.dumps({"schema_version": 1, "maafw_version": "6.0.0"}), encoding="utf-8")
            self.main._EMBEDDED_PYTHON_HOME = tmp
            self.main._IS_EMBEDDED_RUNTIME = True
            try:
                with self.assertRaisesRegex(ValueError, "内置运行时清单无效"):
                    self.main._load_embedded_manifest()
            finally:
                self.main._EMBEDDED_PYTHON_HOME = old_home
                self.main._IS_EMBEDDED_RUNTIME = old_embedded


if __name__ == "__main__":
    unittest.main()
