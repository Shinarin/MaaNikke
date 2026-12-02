from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pyruntime"))

from smoke_agent_pipeline import run


class SmokeIdentityTests(unittest.TestCase):
    def test_external_interpreter_is_rejected_before_native_initialization(self):
        external = ROOT / "temp" / "not-the-embedded-python.exe"
        with self.assertRaisesRegex(ValueError, "内置解释器"):
            run(external, handshake_only=True, project_root=ROOT)


if __name__ == "__main__":
    unittest.main()
