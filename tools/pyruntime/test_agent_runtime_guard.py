import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]


def _load_runtime():
    spec = importlib.util.spec_from_file_location("maanikke_agent_runtime_under_test", ROOT / "agent" / "agent_runtime.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AgentRuntimeGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = _load_runtime()

    def _invoke(self, root: Path, *, embedded: bool, native_version: bytes, library_path: Path, events: list[str]):
        native = types.SimpleNamespace(MaaVersion=mock.Mock(return_value=native_version))

        class Library:
            agent_server_libpath = str(library_path)

            @staticmethod
            def agent_server():
                return native

        class AgentServer:
            @staticmethod
            def start_up(identifier):
                events.append(f"start:{identifier}")
                return True

            @staticmethod
            def join():
                events.append("join")

            @staticmethod
            def shut_down():
                events.append("shutdown")

        package_home = library_path.parent.parent
        maa = types.ModuleType("maa")
        maa.__file__ = str(package_home / "__init__.py")
        maa_agent = types.ModuleType("maa.agent")
        agent_server = types.ModuleType("maa.agent.agent_server")
        agent_server.AgentServer = AgentServer
        library = types.ModuleType("maa.library")
        library.Library = Library
        custom = types.ModuleType("custom")
        custom.register_all = lambda: events.append("register")

        names = ("maa", "maa.agent", "maa.agent.agent_server", "maa.library", "custom")
        saved = {name: sys.modules.get(name) for name in names}
        old_executable = sys.executable
        try:
            sys.modules.update({
                "maa": maa,
                "maa.agent": maa_agent,
                "maa.agent.agent_server": agent_server,
                "maa.library": library,
                "custom": custom,
            })
            if embedded:
                python_home = root / "python"
                (python_home / "Lib" / "site-packages" / "maa" / "bin").mkdir(parents=True, exist_ok=True)
                (python_home / "maanikke-runtime.json").write_text(json.dumps({"maafw_version": "6.0.0"}), encoding="utf-8")
                sys.executable = str(python_home / "python.exe")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.runtime.run_agent(str(root), "socket")
        finally:
            sys.executable = old_executable
            for name, old in saved.items():
                if old is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = old

    def test_matching_embedded_native_completes_lifecycle(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            root = Path(tmp)
            library = root / "python" / "Lib" / "site-packages" / "maa" / "bin" / "MaaAgentServer.dll"
            events = []
            self._invoke(root, embedded=True, native_version=b"v6.0.0", library_path=library, events=events)
            self.assertEqual(events, ["register", "start:socket", "join", "shutdown"])

    def test_embedded_native_version_mismatch_stops_before_custom_and_ipc(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            root = Path(tmp)
            library = root / "python" / "Lib" / "site-packages" / "maa" / "bin" / "MaaAgentServer.dll"
            events = []
            with self.assertRaises(SystemExit):
                self._invoke(root, embedded=True, native_version=b"v5.14.3", library_path=library, events=events)
            self.assertEqual(events, [])

    def test_external_native_version_mismatch_stops_before_custom_and_ipc(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            root = Path(tmp)
            library = root / "site-packages" / "maa" / "bin" / "MaaAgentServer.dll"
            events = []
            with self.assertRaises(SystemExit):
                self._invoke(root, embedded=False, native_version=b"v5.14.3", library_path=library, events=events)
            self.assertEqual(events, [])

    def test_external_library_outside_package_stops_before_custom_and_ipc(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "temp") as tmp:
            root = Path(tmp)
            library = root / "old-native" / "MaaAgentServer.dll"
            events = []
            with self.assertRaises(SystemExit):
                self._invoke(root, embedded=False, native_version=b"v6.0.0", library_path=library, events=events)
            self.assertEqual(events, [])


if __name__ == "__main__":
    unittest.main()
