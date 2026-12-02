"""Exercise the embedded Agent through real MaaFramework Pipeline tasks."""

import argparse
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from maa.agent_client import AgentClient
from maa.controller import CustomController
from maa.library import Library
from maa.resource import Resource
from maa.tasker import Tasker
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_ACTIONS = {"CheckDate", "NodeOverride", "NodeChecklist", "esc"}
REQUIRED_RECOGNITIONS = {"RotatedOCR", "stagenum", "recodatebase", "stagematch"}


class StaticImageController(CustomController):
    def __init__(self, image: np.ndarray):
        super().__init__()
        self.image = np.ascontiguousarray(image, dtype=np.uint8)

    def connect(self) -> bool:
        return True

    def request_uuid(self) -> str:
        return "maanikke-runtime-acceptance"

    def start_app(self, intent: str) -> bool:
        return True

    def stop_app(self, intent: str) -> bool:
        return True

    def screencap(self) -> np.ndarray:
        return self.image

    def click(self, x: int, y: int) -> bool:
        return True

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: int) -> bool:
        return True

    def touch_down(self, contact: int, x: int, y: int, pressure: int) -> bool:
        return True

    def touch_move(self, contact: int, x: int, y: int, pressure: int) -> bool:
        return True

    def touch_up(self, contact: int) -> bool:
        return True

    def click_key(self, keycode: int) -> bool:
        return True

    def input_text(self, text: str) -> bool:
        return True

    def key_down(self, keycode: int) -> bool:
        return True

    def key_up(self, keycode: int) -> bool:
        return True


def _make_test_image(python_exe: Path, image_path: Path) -> None:
    code = r"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import sys
image = Image.new("RGB", (1920, 720), "white")
draw = ImageDraw.Draw(image)
font = ImageFont.load_default(size=160)
draw.text((650, 240), "TEST", font=font, fill="black")
image = image.rotate(6, expand=False, fillcolor="white")
np.save(sys.argv[1], np.array(image))
"""
    subprocess.run([str(python_exe), "-B", "-c", code, str(image_path)], check=True, timeout=30)


def _write_pipeline(path: Path) -> None:
    today = datetime.date.today().isoformat()
    pipeline = {
        "RuntimeActionSmoke": {
            "recognition": {"type": "DirectHit"},
            "action": {
                "type": "Custom",
                "param": {
                    "custom_action": "CheckDate",
                    "custom_action_param": {"dates": [today]},
                },
            },
            "next": ["RuntimeActionNext"],
            "pre_wait_freezes": 0,
            "post_wait_freezes": 0,
        },
        "RuntimeActionNext": {
            "recognition": {"type": "DirectHit"},
            "action": {"type": "DoNothing"},
            "pre_wait_freezes": 0,
            "post_wait_freezes": 0,
        },
        "RuntimeNativeOcrSmoke": {
            "recognition": {
                "type": "OCR",
                "param": {"expected": ["TEST"], "roi": [0, 0, 1920, 720], "threshold": 0.3},
            },
            "action": {"type": "DoNothing"},
            "timeout": 3000,
            "pre_wait_freezes": 0,
            "post_wait_freezes": 0,
        },
        "RuntimeRecoSmoke": {
            "recognition": {
                "type": "Custom",
                "param": {
                    "custom_recognition": "RotatedOCR",
                    "custom_recognition_param": {
                        "expected": "TEST",
                        "threshold": 0.3,
                        "angle_step": 3,
                        "angle_range": 9,
                        "scale_factor": 2,
                        "sharpen_strength": 1.0,
                    },
                    "roi": [0, 0, 1920, 720],
                },
            },
            "action": {"type": "DoNothing"},
            "timeout": 20000,
            "pre_wait_freezes": 0,
            "post_wait_freezes": 0,
        },
    }
    path.write_text(json.dumps(pipeline, ensure_ascii=False, indent=2), encoding="utf-8")


def _completed_nodes(detail) -> dict:
    return {node.name: node for node in detail.nodes}


def _pipeline_custom_names(resource_root: Path) -> tuple[set[str], set[str]]:
    actions = set()
    recognitions = set()

    def visit(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key == "custom_action" and isinstance(item, str):
                    actions.add(item)
                elif key == "custom_recognition" and isinstance(item, str):
                    recognitions.add(item)
                visit(item)
        elif isinstance(value, list):
            for item in value:
                visit(item)

    for pipeline_path in (resource_root / "pipeline").rglob("*.json"):
        visit(json.loads(pipeline_path.read_text(encoding="utf-8")))
    return actions, recognitions


def run(python_exe: Path, handshake_only: bool, project_root: Path) -> dict:
    expected_python = (project_root / "python" / "python.exe").resolve()
    if os.path.normcase(str(python_exe.resolve())) != os.path.normcase(str(expected_python)):
        raise ValueError(f"验收必须使用项目内置解释器: {expected_python}")
    if os.environ.get("MAANIKKE_EXPECT_PROJECT_NATIVE") == "1":
        expected_native = (project_root / "runtimes" / "win-x64" / "native").resolve()
        for name, actual in (
            ("MaaFramework.dll", Library.framework_libpath),
            ("MaaAgentClient.dll", Library.agent_client_libpath),
        ):
            expected = expected_native / name
            if actual is None or os.path.normcase(str(actual.resolve())) != os.path.normcase(str(expected)):
                raise ValueError(f"宿主未加载项目原生库: expected={expected}, actual={actual}")
    client = AgentClient()
    identifier = client.identifier
    if not identifier:
        raise RuntimeError("AgentClient did not provide an identifier")
    client.set_timeout(15000)
    resource = Resource()
    if not client.bind(resource):
        raise RuntimeError("Failed to bind AgentClient to Resource")
    (project_root / "temp").mkdir(exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="runtime_acceptance_", dir=project_root / "temp") as tmp:
        work = Path(tmp)
        agent_log_path = work / "agent.log"
        child_env = os.environ.copy()
        child_env.update({
            "PYTHONIOENCODING": "utf-8",
            "PYTHONUTF8": "1",
            "PYTHONHOME": str(work / "invalid-python-home"),
            "PYTHONPATH": str(work / "invalid-python-path"),
            "MAAFW_BINARY_PATH": str(work / "invalid-maafw-binary"),
            "MAANIKKE_ALLOW_AUTO_INSTALL": "1",
        })
        process = None
        agent_log = ""
        try:
            with agent_log_path.open("w", encoding="utf-8") as log_stream:
                process = subprocess.Popen(
                    [str(python_exe), "-B", "-u", "./agent/main.py", identifier],
                    cwd=project_root,
                    env=child_env,
                    stdout=log_stream,
                    stderr=subprocess.STDOUT,
                )
                if not client.connect():
                    raise RuntimeError("AgentClient.connect() returned False")

                actions = set(client.custom_action_list)
            recognitions = set(client.custom_recognition_list)
            missing_actions = REQUIRED_ACTIONS - actions
            missing_recognitions = REQUIRED_RECOGNITIONS - recognitions
            if missing_actions or missing_recognitions:
                raise AssertionError(f"Missing registrations: actions={missing_actions}, reco={missing_recognitions}")

            summary = {
                "connected": True,
                "custom_action_count": len(actions),
                "custom_recognition_count": len(recognitions),
                "host_native_version": Library.version(),
                "host_framework_lib": str(Library.framework_libpath),
                "host_agent_client_lib": str(Library.agent_client_libpath),
            }
            if not handshake_only:
                used_actions, used_recognitions = _pipeline_custom_names(project_root / "resource" / "base")
                unknown_actions = used_actions - actions
                unknown_recognitions = used_recognitions - recognitions
                if unknown_actions or unknown_recognitions:
                    raise AssertionError(f"Unregistered Pipeline customs: actions={unknown_actions}, reco={unknown_recognitions}")
                summary["pipeline_custom_action_count"] = len(used_actions)
                summary["pipeline_custom_recognition_count"] = len(used_recognitions)

                image_path = work / "rotated_test.npy"
                pipeline_path = work / "acceptance_pipeline.json"
                _make_test_image(python_exe, image_path)
                _write_pipeline(pipeline_path)

                if not resource.post_bundle(project_root / "resource" / "base").wait().succeeded:
                    raise RuntimeError("Failed to load resource/base")
                if not resource.post_pipeline(pipeline_path).wait().succeeded:
                    raise RuntimeError("Failed to load acceptance Pipeline")

                controller = StaticImageController(np.load(image_path))
                if not controller.post_connection().wait().succeeded:
                    raise RuntimeError("Static image controller connection failed")
                tasker = Tasker()
                if not tasker.bind(resource, controller) or not tasker.inited:
                    raise RuntimeError("Tasker initialization failed")
                if not client.register_sink(resource, controller, tasker):
                    raise RuntimeError("Failed to register Agent sinks")
                if not controller.post_screencap().wait().succeeded:
                    raise RuntimeError("Static image screencap failed")
                cached_image = controller.cached_image
                print(f"[acceptance] cached image: shape={cached_image.shape} mean={cached_image.mean():.2f}")

                action_detail = tasker.post_task("RuntimeActionSmoke").get(wait=True)
                if not action_detail or not action_detail.status.succeeded:
                    raise AssertionError(f"Custom action task failed: {action_detail}")
                action_nodes = _completed_nodes(action_detail)
                for name in ("RuntimeActionSmoke", "RuntimeActionNext"):
                    if name not in action_nodes or not action_nodes[name].completed:
                        raise AssertionError(f"Custom action node did not complete: {name}")

                native_detail = tasker.post_task("RuntimeNativeOcrSmoke").get(wait=True)
                native_nodes = _completed_nodes(native_detail) if native_detail else {}
                native_node = native_nodes.get("RuntimeNativeOcrSmoke")
                if not native_detail or not native_detail.status.succeeded or not native_node or not native_node.recognition or not native_node.recognition.hit:
                    raise AssertionError("Native OCR fixture failed before custom recognition")
                print(f"[acceptance] native Pipeline OCR: hit=True raw={native_node.recognition.raw_detail}")

                reco_detail = tasker.post_task("RuntimeRecoSmoke").get(wait=True)
                if not reco_detail or not reco_detail.status.succeeded:
                    raise AssertionError(f"Custom recognition task failed: {reco_detail}")
                reco_nodes = _completed_nodes(reco_detail)
                reco_node = reco_nodes.get("RuntimeRecoSmoke")
                if not reco_node or not reco_node.completed or not reco_node.recognition:
                    raise AssertionError("Custom recognition node did not complete")
                if not reco_node.recognition.hit or reco_node.recognition.box is None:
                    raise AssertionError("RotatedOCR did not return a hit and box")

                summary.update({
                    "custom_action_task": "succeeded",
                    "custom_action_nodes": list(action_nodes),
                    "native_ocr_task": "succeeded",
                    "custom_recognition_task": "succeeded",
                    "custom_recognition_box": str(reco_node.recognition.box),
                })
        finally:
            if client.connected:
                client.disconnect()
            if process is not None:
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    process.wait(timeout=10)
            if agent_log_path.exists():
                agent_log = agent_log_path.read_text(encoding="utf-8", errors="replace")
                if sys.exc_info()[0] is not None:
                    print(f"[acceptance] Agent log:\n{agent_log}", file=sys.stderr)

        expected_lib = str(project_root / "python" / "Lib" / "site-packages" / "maa" / "bin" / "MaaAgentServer.dll")
        if "内置 maafw" not in agent_log or "AgentServer 原生库:" not in agent_log:
            raise AssertionError("Agent log does not prove embedded runtime/native library identity")
        if os.path.normcase(expected_lib) not in os.path.normcase(agent_log):
            raise AssertionError("Agent loaded MaaAgentServer.dll outside the embedded runtime")

        interesting_lines = [
            line for line in agent_log.splitlines()
            if any(token in line for token in ("内置 maafw", "AgentServer 原生库", "CheckDate", "RotatedOCR", "Agent 就绪", "pip"))
        ]
        summary["agent_evidence"] = interesting_lines
        if "pip" in agent_log.lower() or "尝试安装" in agent_log:
            raise AssertionError("Embedded Agent attempted dependency installation")
        if not handshake_only:
            if "[CheckDate]" not in agent_log or "[RotatedOCR] ✅" not in agent_log:
                raise AssertionError("Agent log lacks custom action/recognition evidence")
        return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, default=ROOT / "python" / "python.exe")
    parser.add_argument("--project-root", type=Path, default=ROOT)
    parser.add_argument("--handshake-only", action="store_true")
    args = parser.parse_args()
    try:
        summary = run(args.python.resolve(), args.handshake_only, args.project_root.resolve())
    except Exception as exc:
        print(f"[acceptance] FAILED: {exc}", file=sys.stderr)
        raise
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
