"""Verify damaged embedded runtimes fail offline with actionable messages."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def _launch(project_root: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env.update({
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
        "MAANIKKE_ALLOW_AUTO_INSTALL": "1",
    })
    return subprocess.run(
        [str(project_root / "python" / "python.exe"), "-B", "-u", "./agent/main.py", "failure-state-check"],
        cwd=project_root,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )


def _assert_failed_without_pip(result: subprocess.CompletedProcess, expected: str) -> None:
    output = result.stdout + result.stderr
    if result.returncode == 0:
        raise AssertionError("Damaged runtime unexpectedly started")
    if expected not in output:
        raise AssertionError(f"Missing error message {expected!r}:\n{output}")
    if "pip" in output.lower() or "尝试安装" in output:
        raise AssertionError(f"Embedded runtime attempted installation:\n{output}")


def run() -> dict:
    (ROOT / "temp").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="runtime_failure_ 中文 ", dir=ROOT / "temp") as tmp:
        sandbox = Path(tmp) / "项目 路径"
        shutil.copytree(ROOT / "agent", sandbox / "agent")
        shutil.copytree(ROOT / "python", sandbox / "python")
        results = {}

        maa_home = sandbox / "python" / "Lib" / "site-packages" / "maa"
        shutil.rmtree(maa_home)
        result = _launch(sandbox)
        _assert_failed_without_pip(result, "内置 maafw 无法导入")
        results["missing_maa"] = "failed offline as expected"
        shutil.copytree(ROOT / "python" / "Lib" / "site-packages" / "maa", maa_home)

        metadata = next((sandbox / "python" / "Lib" / "site-packages").glob("maafw-*.dist-info")) / "METADATA"
        content = metadata.read_text(encoding="utf-8")
        if "Version: v5.14.3" not in content:
            raise AssertionError("Unexpected maafw metadata fixture")
        metadata.write_text(content.replace("Version: v5.14.3", "Version: v5.16.1", 1), encoding="utf-8")
        result = _launch(sandbox)
        _assert_failed_without_pip(result, "内置 maafw 版本不匹配")
        results["wrong_version"] = "failed offline as expected"
        metadata.write_text(content, encoding="utf-8")

        numpy_metadata = next((sandbox / "python" / "Lib" / "site-packages").glob("numpy-*.dist-info")) / "METADATA"
        numpy_content = numpy_metadata.read_text(encoding="utf-8")
        numpy_metadata.write_text(numpy_content.replace("Version: 2.5.3", "Version: 9.9.9", 1), encoding="utf-8")
        result = _launch(sandbox)
        _assert_failed_without_pip(result, "内置依赖 numpy 版本不匹配")
        results["wrong_numpy_version"] = "failed offline as expected"

        (sandbox / "python" / "maanikke-runtime.json").unlink()
        result = _launch(sandbox)
        _assert_failed_without_pip(result, "内置运行时清单缺失")
        results["missing_manifest"] = "failed offline as expected"

        results["path_with_spaces_and_chinese"] = str(sandbox)
        return results


def main() -> int:
    try:
        results = run()
    except Exception as exc:
        print(f"[failure-states] FAILED: {exc}", file=sys.stderr)
        raise
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
