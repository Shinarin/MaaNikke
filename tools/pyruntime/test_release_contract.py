import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def _text(relative: str) -> str:
    if os.environ.get("MAANIKKE_DOC_SOURCE") == "git":
        return subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT, text=True, encoding="utf-8")
    return (ROOT / relative).read_text(encoding="utf-8")


class ReleaseContractTests(unittest.TestCase):
    def test_full_package_upgrade_boundary_is_protocol_9_version(self):
        for relative in (
            "README.md",
            "AGENTS.md",
            "DEVELOPMENT.md",
            "docs/dev/embedded-python-plan.md",
            ".kimi-code/skills/maanikke-release/SKILL.md",
        ):
            with self.subTest(relative=relative):
                text = _text(relative)
                self.assertIn("v3.0.6", text)
                self.assertNotIn("3.0.0 之前", text)

    def test_release_mode_is_selected_from_runtime_changes(self):
        text = _text(".kimi-code/skills/maanikke-release/SKILL.md")
        for token in ("PYTHON_CHANGED", "MFAA_CHANGED", "RUNTIME_CHANGED"):
            self.assertIn(token, text)
        self.assertIn("_self_check", text)
        self.assertIn("tools/mfaruntime/sync_release_runtime.py", text)
        self.assertLess(text.index('cp -r agent resource "$TARGET/"'), text.index("python -B tools/mfaruntime/sync_release_runtime.py"))
        self.assertIn('cp -r agent resource "C:/other/MaaNikke/"', text)
        self.assertNotIn("PACKAGE_ENTRIES", text)
        self.assertIn("zip 始终为完整包", text)
        self.assertIn("顶层条目 18 个", text)
        self.assertNotIn("顶层条目 3 个", text)

    def test_final_baseline_validation_precedes_packaging(self):
        text = _text(".kimi-code/skills/maanikke-release/SKILL.md")
        gate = text.index("打包前最终一致性校验")
        package = text.index('TARGET="$TARGET" python - <<\'PY\'')
        self.assertLess(gate, package)
        validation = text[gate:package]
        self.assertIn("_self_check", validation)
        self.assertIn("_verify_native_version", validation)

    def test_packager_always_contains_complete_runtime(self):
        skill = _text(".kimi-code/skills/maanikke-release/SKILL.md")
        marker = 'TARGET="$TARGET" python - <<\'PY\'\n'
        start = skill.index(marker) + len(marker)
        code = skill[start:skill.index("\nPY\n", start)]
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            for mode in ("runtime_update", "business_only"):
                with self.subTest(mode=mode):
                    target = Path(tmp) / mode
                    (target / "agent").mkdir(parents=True)
                    (target / "agent" / "main.py").write_text("# agent", encoding="utf-8")
                    (target / "resource" / "base" / "pipeline").mkdir(parents=True)
                    (target / "resource" / "base" / "pipeline" / "default_pipeline.json").write_text("{}", encoding="utf-8")
                    (target / "interface.json").write_text("{}", encoding="utf-8")
                    (target / "python").mkdir()
                    (target / "python" / "python.exe").write_bytes(b"runtime")
                    env = os.environ.copy()
                    env.update(TARGET=str(target), PYTHONIOENCODING="utf-8")
                    subprocess.run([sys.executable, "-c", code], env=env, check=True, capture_output=True)
                    with zipfile.ZipFile(str(target) + ".zip") as archive:
                        self.assertIsNone(archive.testzip())
                        names = set(archive.namelist())
                        self.assertIn("agent/main.py", names)
                        self.assertIn("resource/base/pipeline/default_pipeline.json", names)
                        self.assertIn("interface.json", names)
                        self.assertIn("python/python.exe", names)


if __name__ == "__main__":
    unittest.main()
