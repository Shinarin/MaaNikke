"""Update MaaNikke's MFAA/MaaFramework components from a pinned official archive."""

import argparse
import ctypes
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
DEFAULT_CACHE = ROOT / "temp" / "mfaruntime_cache"
SUPPORTED_MFAA_VERSION = "2.17.1"
SUPPORTED_MAAFW_VERSION = "6.0.0"
SUPPORTED_AGENT_PROTOCOL = 9
EXPECTED_COMPONENTS = (
    {"source": "runtimes/win-x64/native", "destination": "runtimes/win-x64/native", "type": "directory"},
    {"source": "libs", "destination": "libs", "type": "directory"},
    {"source": "plugins/win-x64", "destination": "plugins/win-x64", "type": "directory"},
    {"source": "MFAAvalonia.exe", "destination": "MaaNikke.exe", "type": "file"},
    {"source": "MFAAvalonia.dll", "destination": "MFAAvalonia.dll", "type": "file"},
    {"source": "MFAAvalonia.deps.json", "destination": "MFAAvalonia.deps.json", "type": "file"},
    {"source": "MFAAvalonia.runtimeconfig.json", "destination": "MFAAvalonia.runtimeconfig.json", "type": "file"},
    {"source": "libloader.dll", "destination": "libloader.dll", "type": "file"},
)


def verify_sha256(path: Path, expected: str) -> None:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual.lower() != expected.lower():
        raise ValueError(f"SHA256 mismatch for {path.name}: expected {expected}, got {actual}")


def _relative_path(value: str) -> Path:
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError(f"Invalid relative path: {value!r}")
    posix = PurePosixPath(value)
    path = Path(value)
    if posix.is_absolute() or path.is_absolute() or path.drive or any(part in {"", ".", ".."} for part in posix.parts):
        raise ValueError(f"Invalid relative path: {value!r}")
    return path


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
        raise ValueError("Unsupported MFAA runtime lock schema")
    if (
        lock.get("mfaa_version") != SUPPORTED_MFAA_VERSION
        or lock.get("maafw_version") != SUPPORTED_MAAFW_VERSION
        or lock.get("agent_protocol") != SUPPORTED_AGENT_PROTOCOL
    ):
        raise ValueError("不支持的 MFAA/MaaFramework 运行时基线")
    artifact = lock.get("artifact")
    if not isinstance(artifact, dict) or not re.fullmatch(r"[0-9a-f]{64}", artifact.get("sha256", "")):
        raise ValueError("Invalid MFAA archive SHA256")
    _validate_artifact_filename(artifact.get("filename"))
    if artifact["filename"] != f"MFAAvalonia-v{lock['mfaa_version']}-win-x64.zip":
        raise ValueError("MFAA archive filename/version mismatch")
    if not artifact.get("url", "").startswith("https://"):
        raise ValueError("Invalid MFAA archive definition")
    components = lock.get("components")
    if components != list(EXPECTED_COMPONENTS):
        raise ValueError("MFAA component allowlist mismatch")
    for component in components:
        _relative_path(component["source"])
        _relative_path(component["destination"])
    required = lock.get("required_files")
    if not isinstance(required, list) or not required:
        raise ValueError("MFAA required file list is empty")
    destinations = [component["destination"] for component in components]
    for name in required:
        _relative_path(name)
        if not any(name == destination or name.startswith(destination + "/") for destination in destinations):
            raise ValueError(f"Required file is outside the component allowlist: {name}")
    return lock


def _download(artifact: dict, cache_dir: Path, offline: bool) -> Path:
    target = _cache_target(cache_dir, artifact["filename"])
    if target.exists():
        verify_sha256(target, artifact["sha256"])
        print(f"[mfaruntime] cache {target.name}")
        return target
    if offline:
        raise FileNotFoundError(f"Offline cache miss: {target}")
    cache_dir.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(target.suffix + ".part")
    if partial.exists():
        partial.unlink()
    print(f"[mfaruntime] download {artifact['filename']}")
    try:
        with urllib.request.urlopen(artifact["url"], timeout=180) as response, partial.open("wb") as stream:
            shutil.copyfileobj(response, stream, length=1024 * 1024)
        verify_sha256(partial, artifact["sha256"])
        os.replace(partial, target)
    finally:
        if partial.exists():
            partial.unlink()
    return target


def _extract_components(archive_path: Path, staging: Path, components: list[dict]) -> None:
    staging.mkdir(parents=True, exist_ok=False)
    written = set()
    with zipfile.ZipFile(archive_path) as archive:
        for component in components:
            source = component["source"]
            directory = component["type"] == "directory"
            prefix = source + "/" if directory else source
            matches = [member for member in archive.infolist() if member.filename.startswith(prefix)]
            if directory:
                matches = [member for member in matches if member.filename != source + "/"]
            else:
                matches = [member for member in matches if member.filename == source]
            if not matches:
                raise FileNotFoundError(f"MFAA archive component is missing: {source}")
            component_root = (staging / _relative_path(component["destination"])).resolve()
            for member in matches:
                relative = member.filename[len(prefix):] if directory else ""
                if directory and not relative:
                    continue
                target = (component_root / relative).resolve() if directory else component_root
                if not target.is_relative_to(component_root) or target == component_root and directory:
                    raise ValueError(f"Unsafe archive member: {member.filename}")
                key = os.path.normcase(str(target))
                if key in written:
                    raise ValueError(f"Duplicate archive destination: {member.filename}")
                written.add(key)
                if member.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source_stream, target.open("wb") as target_stream:
                    shutil.copyfileobj(source_stream, target_stream)


def _verify_native_version(staging: Path, expected: str) -> str:
    if os.name != "nt":
        raise RuntimeError("MFAA native verification is only supported on Windows")
    native = staging / "runtimes" / "win-x64" / "native"
    framework_path = native / "MaaFramework.dll"
    if not framework_path.is_file():
        raise FileNotFoundError(f"Missing native framework: {framework_path}")
    with os.add_dll_directory(str(native)):
        framework = ctypes.WinDLL(str(framework_path))
        framework.MaaVersion.restype = ctypes.c_char_p
        framework.MaaVersion.argtypes = []
        raw = framework.MaaVersion()
    actual = raw.decode("utf-8") if raw else ""
    if actual.lstrip("vV") != expected:
        raise ValueError(f"Native MaaFramework version mismatch: expected {expected}, got {actual or 'unknown'}")
    return actual


def _remove_path(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def _replace_path(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    _remove_path(destination)
    if source.is_dir():
        shutil.move(str(source), str(destination))
    else:
        os.replace(source, destination)


def _copy_path(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        shutil.copytree(source, destination, dirs_exist_ok=True)
    else:
        shutil.copy2(source, destination)


def _assert_no_running_processes(target: Path) -> None:
    """Refuse to replace binaries under a running installation; never kill processes."""
    if os.name != "nt":
        return
    command = [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process -Filter \"Name='MaaNikke.exe' OR Name='python.exe' OR Name='pythonw.exe'\" | Select-Object -ExpandProperty ExecutablePath",
    ]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15, check=False)
    if result.returncode:
        raise RuntimeError(f"无法检查目标目录进程占用: {result.stderr.strip()}")
    target_root = target.resolve()
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        executable = Path(line.strip()).resolve()
        if executable.is_relative_to(target_root):
            raise RuntimeError(f"目标目录程序正在运行，请先关闭后再更新: {executable}")


def update_mfa_runtime(lock_path: Path, target: Path, cache_dir: Path, offline: bool, backup_dir: Path) -> dict:
    lock = load_lock(lock_path)
    target = target.resolve()
    _assert_no_running_processes(target)
    if target.exists() and not target.is_dir():
        raise NotADirectoryError(target)
    target.mkdir(parents=True, exist_ok=True)
    backup_dir = backup_dir.resolve()
    if backup_dir.exists():
        raise FileExistsError(f"Refusing to overwrite existing backup: {backup_dir}")
    for component in EXPECTED_COMPONENTS:
        if backup_dir.is_relative_to((target / component["destination"]).resolve()):
            raise ValueError("Backup directory cannot be inside a replaced component")

    archive = _download(lock["artifact"], cache_dir.resolve(), offline)
    work_root = target / "temp"
    work_root.mkdir(exist_ok=True)
    staging = work_root / f".mfaruntime.building-{os.getpid()}"
    if staging.exists():
        raise FileExistsError(f"Stale MFAA build directory: {staging}")
    try:
        _extract_components(archive, staging, lock["components"])
        missing = [name for name in lock["required_files"] if not (staging / name).is_file()]
        if missing:
            raise FileNotFoundError(f"MFAA archive is missing required files: {', '.join(missing)}")
        native_version = _verify_native_version(staging, lock["maafw_version"])

        backup_dir.mkdir(parents=True)
        for component in EXPECTED_COMPONENTS:
            destination = target / component["destination"]
            if destination.exists() or destination.is_symlink():
                _copy_path(destination, backup_dir / component["destination"])

        touched = []
        try:
            for component in EXPECTED_COMPONENTS:
                touched.append(component)
                _replace_path(staging / component["destination"], target / component["destination"])
        except Exception as install_error:
            rollback_errors = []
            for component in reversed(touched):
                destination = target / component["destination"]
                backup = backup_dir / component["destination"]
                try:
                    _remove_path(destination)
                except Exception as rollback_error:
                    rollback_errors.append(f"{component['destination']} 清理: {rollback_error}")
                try:
                    if backup.exists():
                        _copy_path(backup, destination)
                except Exception as rollback_error:
                    rollback_errors.append(f"{component['destination']} 恢复: {rollback_error}")
            if rollback_errors:
                raise RuntimeError(f"MFAA update failed and rollback was incomplete: {'; '.join(rollback_errors)}") from install_error
            raise

        files = sum(
            len([path for path in (target / component["destination"]).rglob("*") if path.is_file()])
            if (target / component["destination"]).is_dir()
            else 1
            for component in EXPECTED_COMPONENTS
        )
        return {
            "mfaa_version": lock["mfaa_version"],
            "maafw_version": lock["maafw_version"],
            "native_version": native_version,
            "agent_protocol": lock["agent_protocol"],
            "files": files,
            "target": str(target),
            "backup": str(backup_dir),
        }
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="MaaNikke project or package root")
    parser.add_argument("--lock-file", type=Path, default=DEFAULT_LOCK)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--backup-dir", type=Path)
    parser.add_argument("--offline", action="store_true", help="Use only the verified cached MFAA archive")
    args = parser.parse_args()
    backup = args.backup_dir or args.target / "temp" / "mfaruntime-backup"
    try:
        summary = update_mfa_runtime(args.lock_file.resolve(), args.target, args.cache_dir.resolve(), args.offline, backup)
    except Exception as exc:
        print(f"[mfaruntime] ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
