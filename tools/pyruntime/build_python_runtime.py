"""Build MaaNikke's self-contained Windows Python runtime from pinned artifacts."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOCK = Path(__file__).with_name("runtime-lock.json")
DEFAULT_CACHE = ROOT / "temp" / "pyruntime_cache"
EXPECTED_WHEELS = {"maafw", "numpy", "Pillow", "StrEnum"}
SUPPORTED_AGENT_PROTOCOL = 9
SUPPORTED_GUI_SERIES = "6.0"
REQUIRED_MAAFW_VERSION = "6.0.0"


def verify_sha256(path: Path, expected: str) -> None:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual.lower() != expected.lower():
        raise ValueError(f"SHA256 mismatch for {path.name}: expected {expected}, got {actual}")


def safe_extract(archive: zipfile.ZipFile, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    for member in archive.infolist():
        target = (destination / member.filename).resolve()
        if not target.is_relative_to(root):
            raise ValueError(f"Unsafe archive member: {member.filename}")
    archive.extractall(destination)


def write_pth_file(python_home: Path, python_version: str) -> None:
    match = re.fullmatch(r"(\d+)\.(\d+)\.\d+", python_version)
    if not match:
        raise ValueError(f"Unsupported Python version: {python_version}")
    pth_name = f"python{match.group(1)}{match.group(2)}._pth"
    content = "\n".join([
        f"python{match.group(1)}{match.group(2)}.zip",
        ".",
        r"Lib\site-packages",
        "#import site",
        "",
    ])
    (python_home / pth_name).write_text(content, encoding="utf-8", newline="\n")


def prune_site_packages(site_packages: Path) -> None:
    numpy_home = site_packages / "numpy"
    test_dirs = list(numpy_home.rglob("tests")) if numpy_home.exists() else []
    cache_dirs = list(site_packages.rglob("__pycache__"))
    for directory in sorted(test_dirs + cache_dirs, key=lambda p: len(p.parts), reverse=True):
        if directory.is_dir():
            shutil.rmtree(directory)
    for bytecode in site_packages.rglob("*.pyc"):
        bytecode.unlink()


def prune_agent_binaries(site_packages: Path, required_dlls: list[str]) -> None:
    bin_dir = site_packages / "maa" / "bin"
    missing = [name for name in required_dlls if not (bin_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing Agent native libraries: {', '.join(missing)}")
    for path in bin_dir.iterdir():
        if path.name in required_dlls:
            continue
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
    (bin_dir / "plugins").mkdir(exist_ok=True)


def _validate_artifact_filename(filename: str) -> str:
    if (
        not isinstance(filename, str)
        or not filename
        or filename in {".", ".."}
        or "/" in filename
        or "\\" in filename
        or Path(filename).drive
        or Path(filename).name != filename
    ):
        raise ValueError(f"Invalid artifact filename: {filename!r}")
    return filename


def _cache_target(cache_dir: Path, filename: str) -> Path:
    _validate_artifact_filename(filename)
    cache_root = cache_dir.resolve()
    target = (cache_root / filename).resolve()
    if target.parent != cache_root:
        raise ValueError(f"Artifact filename escapes cache directory: {filename!r}")
    return target


def load_lock(lock_path: Path) -> dict:
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    if lock.get("schema_version") != 1:
        raise ValueError("Unsupported runtime lock schema")
    python = lock["python"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", python["version"]):
        raise ValueError("Invalid Python version")
    if python["filename"] != f"python-{python['version']}-embed-amd64.zip":
        raise ValueError("Python filename/version mismatch")
    wheels = lock["wheels"]
    names = {wheel["name"] for wheel in wheels}
    if names != EXPECTED_WHEELS or len(wheels) != len(EXPECTED_WHEELS):
        raise ValueError(f"Wheel set must be exactly: {sorted(EXPECTED_WHEELS)}")
    maafw = next(wheel for wheel in wheels if wheel["name"] == "maafw")
    if (
        lock.get("agent_protocol") != SUPPORTED_AGENT_PROTOCOL
        or lock.get("gui_maafw_series") != SUPPORTED_GUI_SERIES
        or maafw["version"] != REQUIRED_MAAFW_VERSION
    ):
        raise ValueError("不支持的 Agent 运行时基线")
    for artifact in [python, *wheels]:
        _validate_artifact_filename(artifact["filename"])
        if not re.fullmatch(r"[0-9a-f]{64}", artifact["sha256"]):
            raise ValueError(f"Invalid SHA256 for {artifact['filename']}")
    cp_tag = "cp" + "".join(python["version"].split(".")[:2])
    for wheel in wheels:
        if wheel["name"] in {"numpy", "Pillow"} and f"-{cp_tag}-{cp_tag}-" not in wheel["filename"]:
            raise ValueError(f"{wheel['name']} wheel does not match Python {cp_tag}")
    if not lock.get("agent_native_dlls"):
        raise ValueError("Agent native DLL list is empty")
    return lock


def _validate_manifest_baseline(manifest: dict, lock: dict) -> None:
    """Compare runtime identity semantically, independent of lock file byte formatting."""
    expected = {
        "schema_version": 1,
        "python_version": lock["python"]["version"],
        "maafw_version": next(wheel["version"] for wheel in lock["wheels"] if wheel["name"] == "maafw"),
        "agent_protocol": lock["agent_protocol"],
        "gui_maafw_series": lock["gui_maafw_series"],
        "dependencies": {wheel["name"]: wheel["version"] for wheel in lock["wheels"] if wheel["name"] != "maafw"},
    }
    actual = {field: manifest.get(field) for field in expected}
    if actual != expected:
        raise ValueError(f"内置运行时清单与当前锁文件基线不匹配: expected={expected}, actual={actual}")


def _download(artifact: dict, cache_dir: Path, offline: bool) -> Path:
    target = _cache_target(cache_dir, artifact["filename"])
    if target.exists():
        verify_sha256(target, artifact["sha256"])
        print(f"[pyruntime] cache {target.name}")
        return target
    if offline:
        raise FileNotFoundError(f"Offline cache miss: {target}")
    partial = target.with_suffix(target.suffix + ".part")
    if partial.exists():
        partial.unlink()
    print(f"[pyruntime] download {artifact['filename']}")
    try:
        with urllib.request.urlopen(artifact["url"], timeout=120) as response, partial.open("wb") as stream:
            shutil.copyfileobj(response, stream, length=1024 * 1024)
        verify_sha256(partial, artifact["sha256"])
        os.replace(partial, target)
    finally:
        if partial.exists():
            partial.unlink()
    return target


def _extract_wheel(wheel_path: Path, site_packages: Path) -> None:
    with zipfile.ZipFile(wheel_path) as archive:
        for member in archive.infolist():
            if any(part.endswith(".data") for part in PurePosixPath(member.filename).parts):
                raise ValueError(f"Unsupported wheel .data layout: {wheel_path.name}")
        safe_extract(archive, site_packages)


def _self_check(python_home: Path, lock_path: Path = DEFAULT_LOCK) -> None:
    python_home = python_home.resolve()
    lock = load_lock(Path(lock_path))
    manifest = json.loads((python_home / "maanikke-runtime.json").read_text(encoding="utf-8"))
    _validate_manifest_baseline(manifest, lock)
    code = r"""
import importlib.metadata as metadata
import json
from pathlib import Path
import sys

home = Path(sys.executable).resolve().parent
manifest = json.loads((home / "maanikke-runtime.json").read_text(encoding="utf-8"))
assert sys.flags.isolated == 1, sys.flags
assert "site" not in sys.modules
modules = {}
for import_name, distribution in (("maa", "maafw"), ("numpy", "numpy"), ("PIL", "Pillow"), ("strenum", "StrEnum")):
    module = __import__(import_name)
    module_path = Path(module.__file__).resolve()
    assert module_path.is_relative_to(home), (import_name, module_path)
    actual = metadata.version(distribution).lstrip("vV")
    expected = manifest["maafw_version"] if distribution == "maafw" else manifest["dependencies"][distribution]
    assert actual == expected, (distribution, actual, expected)
    modules[import_name] = str(module_path)

import numpy as np
assert np.dot(np.array([2, 3]), np.array([4, 5])) == 23
from PIL import Image, ImageFilter
image = Image.new("RGB", (8, 8), "white").resize((16, 16), Image.Resampling.LANCZOS)
assert image.filter(ImageFilter.GaussianBlur(1)).size == (16, 16)

from maa.agent.agent_server import AgentServer
from maa.library import Library
Library.agent_server()
assert Path(Library.agent_server_libpath).resolve().is_relative_to(home)
print(json.dumps({"isolated": True, "sys_path": sys.path, "modules": modules}, ensure_ascii=False))
"""
    env = os.environ.copy()
    env["PYTHONHOME"] = str(ROOT / "temp" / "nonexistent-python-home")
    env["PYTHONPATH"] = str(ROOT / "temp" / "nonexistent-python-path")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [str(python_home / "python.exe"), "-B", "-c", code],
        cwd=python_home,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=90,
    )
    if result.returncode:
        raise RuntimeError(f"Runtime self-check failed:\n{result.stdout}\n{result.stderr}")
    print(result.stdout.strip())


def build_runtime(lock_path: Path, target: Path, cache_dir: Path, offline: bool) -> Path:
    if os.name != "nt":
        raise RuntimeError("The Windows embedded runtime can only be built on Windows")
    lock = load_lock(lock_path)
    target = target.resolve()
    final_home = target / "python"
    if final_home.exists():
        raise FileExistsError(f"Refusing to overwrite existing runtime: {final_home}")
    target.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    artifacts = [lock["python"], *lock["wheels"]]
    archives = [_download(artifact, cache_dir, offline) for artifact in artifacts]
    python_archive, wheel_archives = archives[0], archives[1:]

    staging = target / f".python.building-{os.getpid()}"
    if staging.exists():
        raise FileExistsError(f"Stale build directory: {staging}")
    try:
        with zipfile.ZipFile(python_archive) as archive:
            safe_extract(archive, staging)
        site_packages = staging / "Lib" / "site-packages"
        for wheel_path in wheel_archives:
            _extract_wheel(wheel_path, site_packages)

        prune_agent_binaries(site_packages, lock["agent_native_dlls"])
        for unused in ("MaaAgentBinary", "maaagentbinary"):
            unused_path = site_packages / unused
            if unused_path.is_dir():
                shutil.rmtree(unused_path)
            elif unused_path.exists():
                unused_path.unlink()
        prune_site_packages(site_packages)
        write_pth_file(staging, lock["python"]["version"])

        wheels = {wheel["name"]: wheel["version"] for wheel in lock["wheels"]}
        manifest = {
            "schema_version": 1,
            "python_version": lock["python"]["version"],
            "maafw_version": wheels["maafw"],
            "agent_protocol": lock["agent_protocol"],
            "gui_maafw_series": lock["gui_maafw_series"],
            "dependencies": {name: version for name, version in wheels.items() if name != "maafw"},
            "lock_sha256": hashlib.sha256(lock_path.read_bytes()).hexdigest(),
        }
        (staging / "maanikke-runtime.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        _self_check(staging, lock_path)
        shutil.move(str(staging), str(final_home))
    except Exception:
        if final_home.exists():
            shutil.rmtree(final_home)
        if staging.exists():
            shutil.rmtree(staging)
        raise

    files = [path for path in final_home.rglob("*") if path.is_file()]
    size = sum(path.stat().st_size for path in files)
    print(f"[pyruntime] ready {final_home}")
    print(f"[pyruntime] files={len(files)} bytes={size} MiB={size / 1024 / 1024:.1f}")
    return final_home


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="Directory that will receive python/")
    parser.add_argument("--lock-file", type=Path, default=DEFAULT_LOCK)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--offline", action="store_true", help="Use only verified files already in the cache")
    args = parser.parse_args()
    try:
        build_runtime(args.lock_file.resolve(), args.target, args.cache_dir.resolve(), args.offline)
    except Exception as exc:
        print(f"[pyruntime] ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
