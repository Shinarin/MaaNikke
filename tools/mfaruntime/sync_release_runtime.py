"""Synchronize a verified MaaNikke build into another installation with rollback."""

import argparse
import json
import os
from pathlib import Path
import shutil
import sys

from update_mfa_runtime import _assert_no_running_processes, _copy_path, _remove_path, _replace_path, _verify_native_version

ROOT = Path(__file__).resolve().parents[2]
SYNC_COMPONENTS = (
    "agent",
    "resource",
    "interface.json",
    "DependencySetup_依赖库安装_win.bat",
    "python",
    "runtimes/win-x64/native",
    "libs",
    "plugins/win-x64",
    "MaaNikke.exe",
    "MFAAvalonia.dll",
    "MFAAvalonia.deps.json",
    "MFAAvalonia.runtimeconfig.json",
    "libloader.dll",
)
REQUIRED_SOURCE_FILES = (
    "agent/main.py",
    "resource/base/pipeline/default_pipeline.json",
    "interface.json",
    "DependencySetup_依赖库安装_win.bat",
    "python/python.exe",
    "python/maanikke-runtime.json",
    "python/Lib/site-packages/maa/bin/MaaAgentServer.dll",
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
)


def _validate_source(source: Path) -> dict:
    missing = [relative for relative in REQUIRED_SOURCE_FILES if not (source / relative).is_file()]
    if missing:
        raise FileNotFoundError(f"Release build is incomplete: {', '.join(missing)}")
    manifest = json.loads((source / "python" / "maanikke-runtime.json").read_text(encoding="utf-8"))
    if (
        manifest.get("schema_version") != 1
        or manifest.get("maafw_version") != "6.0.0"
        or manifest.get("agent_protocol") != 9
        or manifest.get("gui_maafw_series") != "6.0"
    ):
        raise ValueError("Release Python runtime baseline mismatch")
    native_version = _verify_native_version(source, "6.0.0")
    return {"manifest": manifest, "native_version": native_version}


def _rollback(touched: list[str], target: Path, backup_dir: Path, install_error: Exception) -> None:
    errors = []
    for relative in reversed(touched):
        destination = target / relative
        backup = backup_dir / relative
        try:
            _remove_path(destination)
        except Exception as rollback_error:
            errors.append(f"{relative} 清理: {rollback_error}")
        try:
            if backup.exists():
                _copy_path(backup, destination)
        except Exception as rollback_error:
            errors.append(f"{relative} 恢复: {rollback_error}")
    if errors:
        raise RuntimeError(f"Release sync failed and rollback was incomplete: {'; '.join(errors)}") from install_error


def sync_release_runtime(source: Path, target: Path, backup_dir: Path) -> dict:
    source = source.resolve()
    target = target.resolve()
    backup_dir = backup_dir.resolve()
    if not source.is_dir():
        raise NotADirectoryError(f"Release source does not exist: {source}")
    if source == target or source.is_relative_to(target) or target.is_relative_to(source):
        raise ValueError("Release source and target must be independent directories")
    if target.exists() and not target.is_dir():
        raise NotADirectoryError(target)
    if backup_dir.exists():
        raise FileExistsError(f"Refusing to overwrite existing backup: {backup_dir}")
    for relative in SYNC_COMPONENTS:
        if backup_dir.is_relative_to((target / relative).resolve()):
            raise ValueError("Backup directory cannot be inside a replaced component")

    _assert_no_running_processes(target)
    verification = _validate_source(source)
    target.mkdir(parents=True, exist_ok=True)
    work_root = target / "temp"
    work_root.mkdir(exist_ok=True)
    staging = work_root / f".release-sync.building-{os.getpid()}"
    if staging.exists():
        raise FileExistsError(f"Stale release sync directory: {staging}")

    try:
        for relative in SYNC_COMPONENTS:
            _copy_path(source / relative, staging / relative)
        backup_dir.mkdir(parents=True)
        for relative in SYNC_COMPONENTS:
            destination = target / relative
            if destination.exists() or destination.is_symlink():
                _copy_path(destination, backup_dir / relative)

        touched = []
        try:
            for relative in SYNC_COMPONENTS:
                touched.append(relative)
                _replace_path(staging / relative, target / relative)
        except Exception as install_error:
            _rollback(touched, target, backup_dir, install_error)
            raise

        return {
            "maafw_version": verification["manifest"]["maafw_version"],
            "native_version": verification["native_version"],
            "agent_protocol": verification["manifest"]["agent_protocol"],
            "components": len(SYNC_COMPONENTS),
            "source": str(source),
            "target": str(target),
            "backup": str(backup_dir),
        }
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Verified build directory")
    parser.add_argument("--target", type=Path, required=True, help="Installation directory to update")
    parser.add_argument("--backup-dir", type=Path, required=True, help="New directory for the previous installation components")
    args = parser.parse_args()
    try:
        summary = sync_release_runtime(args.source, args.target, args.backup_dir)
    except Exception as exc:
        print(f"[release-sync] ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
