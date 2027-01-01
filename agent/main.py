"""
maanikke_agent 启动入口

用法:
    python main.py <socket_id>

    MFAA 实际 argv 只有位置参数 socket_id（实证见 logs/ 中 agent stdout 的
    sys.argv 打印）；实例信息经 MFA_INSTANCE_ID / MFA_INSTANCE_NAME / PI_*
    环境变量传递。解析仍兼容 socket_id= 前缀形式（防御性，适配其他 Client）。

运行流程:
    1. 设定 CWD → 项目根目录
    2. 添加 sys.path → 确保内部模块可导入
    3. 初始化运行时路径 (config / resource / debug 目录映射)
    4. 校验内置 maafw；外部 Python 仅在显式允许时自动安装
    5. 调用 agent_runtime.run_agent() 启动 AgentServer
"""

import os
import sys

# =====================================================================
# 阶段0: 基础环境设定
# =====================================================================
# 确保 stdout/stderr 均为 UTF-8，防止中文日志在 Windows 下乱码
sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
sys.stderr.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]

# Python 版本检查：utils.params / utils.runtime_paths 等模块使用了 3.10+ 语法
# （如 str | None 联合类型注解），低版本会在 import 阶段直接崩溃，必须最先检查
if sys.version_info < (3, 10):
    print(
        f"[maanikke] ❌ 需要 Python 3.10 或更高版本，当前: {sys.version.split()[0]}",
        file=sys.stderr,
    )
    sys.exit(1)

# 获取当前文件所在目录 → 向上两级即为项目根目录
# 例如: .../agent/main.py → project_root = .../
current_file_path = os.path.abspath(__file__)
current_script_dir = os.path.dirname(current_file_path)  # .../agent/
project_root_dir = os.path.dirname(current_script_dir)   # .../           (项目根)

# 切换 CWD 到项目根目录（MAA 管线文件使用相对路径，需要 CWD 正确）
if os.getcwd() != project_root_dir:
    os.chdir(project_root_dir)
print(f"[maanikke] CWD 设定: {os.getcwd()}")

# 将 agent 包所在目录加入 sys.path（使 from bootstrap import ... 生效）
if current_script_dir not in sys.path:
    sys.path.insert(0, current_script_dir)

# =====================================================================
# 阶段1: 路径初始化
# =====================================================================
from bootstrap import configure_initial_runtime_paths

configure_initial_runtime_paths(project_root_dir)


# =====================================================================
# 阶段2: maafw 环境保障
# =====================================================================

_MAAFW_REQUIRED_VERSION = "6.0.0"
_PIP_INSTALL_TIMEOUT = 300
_EMBEDDED_PYTHON_HOME = os.path.join(project_root_dir, "python")
_IS_EMBEDDED_RUNTIME = os.path.normcase(os.path.dirname(sys.executable)) == os.path.normcase(_EMBEDDED_PYTHON_HOME)


def _clear_maafw_binary_override() -> None:
    """Always use the maafw package's own native AgentServer, never an external override."""
    os.environ.pop("MAAFW_BINARY_PATH", None)


def _auto_install_allowed(embedded: bool, environ: dict[str, str]) -> bool:
    return not embedded and environ.get("MAANIKKE_ALLOW_AUTO_INSTALL") == "1"


def _check_embedded_version(ver: str, expected: str) -> bool:
    return bool(ver and expected and ver.lstrip("vV") == expected.lstrip("vV"))


def _install_output_matches(output: str, expected: str) -> bool:
    return _check_embedded_version(output.strip(), expected)


def _check_installed_version(ver: str) -> tuple[bool, str]:
    """外部 Python 回滚模式只接受协议 9 的 maafw 6.0.x。"""
    ver = ver.lstrip("vV")
    try:
        parts = tuple(int(p) for p in ver.split(".")[:3])
    except ValueError:
        return False, ""
    if len(parts) < 2 or parts[0] != 6 or parts[1] != 0:
        return False, ""
    note = "（同 minor，patch 级兼容）" if ver != _MAAFW_REQUIRED_VERSION else ""
    return True, note


def _load_embedded_manifest() -> dict | None:
    if not _IS_EMBEDDED_RUNTIME:
        return None
    import json

    manifest_path = os.path.join(_EMBEDDED_PYTHON_HOME, "maanikke-runtime.json")
    if not os.path.isfile(manifest_path):
        raise ValueError("内置运行时清单缺失")
    with open(manifest_path, encoding="utf-8") as stream:
        manifest = json.load(stream)
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("内置运行时清单无效")
    string_fields = ("python_version", "maafw_version", "gui_maafw_series")
    if any(not isinstance(manifest.get(field), str) or not manifest[field] for field in string_fields):
        raise ValueError("内置运行时清单无效")
    if type(manifest.get("agent_protocol")) is not int:
        raise ValueError("内置运行时清单无效")
    dependencies = manifest.get("dependencies")
    if not isinstance(dependencies, dict) or set(dependencies) != {"numpy", "Pillow", "StrEnum"}:
        raise ValueError("内置运行时清单无效")
    if any(not isinstance(version, str) or not version for version in dependencies.values()):
        raise ValueError("内置运行时清单无效")
    if (
        manifest["agent_protocol"] != 9
        or manifest["gui_maafw_series"] != "6.0"
        or manifest["maafw_version"] != _MAAFW_REQUIRED_VERSION
    ):
        raise ValueError("不支持的 Agent 运行时基线")
    expected_python = tuple(int(part) for part in manifest["python_version"].split("."))
    if sys.version_info[:3] != expected_python:
        raise ValueError(f"内置解释器版本不匹配: {sys.version.split()[0]} != {manifest['python_version']}")
    return manifest


def _ensure_maafw() -> bool:
    """内置模式严格校验清单；外部模式仅在显式允许时用 pip 修复。"""
    import subprocess

    python_exe = sys.executable
    _clear_maafw_binary_override()
    print(f"[maanikke] Python 路径: {python_exe}")
    try:
        embedded_manifest = _load_embedded_manifest()
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"[maanikke] ❌ {exc}；请重新下载 v3.0.0 或更高版本的完整安装包", file=sys.stderr)
        return False
    if _IS_EMBEDDED_RUNTIME:
        print(f"[maanikke] 内置运行时 sys.path = {sys.path}")

    # ── 1. 快速检查：模块可导入且版本符合当前运行模式 ──
    try:
        import maa  # noqa: F401
    except ImportError as exc:
        if _IS_EMBEDDED_RUNTIME:
            print(f"[maanikke] ❌ 内置 maafw 无法导入: {exc}；请重新下载完整安装包", file=sys.stderr)
            return False
        print("[maanikke] maafw 未安装")
    else:
        from importlib.metadata import version, PackageNotFoundError
        try:
            installed_ver = version("maafw")
        except PackageNotFoundError:
            installed_ver = ""
        if _IS_EMBEDDED_RUNTIME:
            expected_ver = embedded_manifest["maafw_version"]
            if not _check_embedded_version(installed_ver, expected_ver):
                print(
                    f"[maanikke] ❌ 内置 maafw 版本不匹配: 期望 {expected_ver}，实际 {installed_ver or '未知'}；请重新下载完整安装包",
                    file=sys.stderr,
                )
                return False
            print(f"[maanikke] 内置 maafw {installed_ver} 已就绪（Agent 协议 {embedded_manifest['agent_protocol']}）")
            return True
        acceptable, note = _check_installed_version(installed_ver)
        if acceptable:
            print(f"[maanikke] maafw {installed_ver} 已就绪{note}")
            return True
        print(f"[maanikke] maafw 版本 {installed_ver or '未知'} 不在协议 9 兼容范围 (6.0.x)")

    if not _auto_install_allowed(_IS_EMBEDDED_RUNTIME, os.environ):
        print(
            "[maanikke] ❌ Agent 依赖未就绪且自动安装未启用；请使用完整安装包，或在外部 Python 回滚模式下设置 MAANIKKE_ALLOW_AUTO_INSTALL=1",
            file=sys.stderr,
        )
        return False

    # ── 2. 确认 pip 可用 ──
    try:
        subprocess.run(
            [python_exe, "-m", "pip", "--version"],
            capture_output=True, check=True, timeout=30,
        )
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        print(
            "[maanikke] ❌ pip 未安装！",
            "请先运行: python -m ensurepip",
            "或重新安装 Python 并勾选 'Add Python to PATH'",
            sep="\n", file=sys.stderr,
        )
        return False

    # ── 3. 安装（直连 → 清华源回退 → --user 兜底） ──
    base_cmd = [
        python_exe, "-m", "pip", "install",
        f"maafw=={_MAAFW_REQUIRED_VERSION}",
    ]

    strategies = [
        ("直连 PyPI", base_cmd),
        ("清华镜像", base_cmd + ["-i", "https://pypi.tuna.tsinghua.edu.cn/simple"]),
        ("直连 + --user", base_cmd + ["--user"]),
        ("清华镜像 + --user", base_cmd + ["--user", "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"]),
    ]

    for label, cmd in strategies:
        print(f"[maanikke] 尝试安装 ({label})...")
        try:
            # 硬超时兜底：网络黑洞会让 pip 下载永久挂死，必须能超时退出
            subprocess.check_call(cmd, timeout=_PIP_INSTALL_TIMEOUT)
        except subprocess.TimeoutExpired:
            print(f"[maanikke] ({label}) 超过 {_PIP_INSTALL_TIMEOUT}s 未完成，判定网络不通，尝试下一个策略...")
            continue
        except subprocess.CalledProcessError:
            print(f"[maanikke] ({label}) 失败，尝试下一个策略...")
            continue

        # 安装命令成功 → 子进程验证
        try:
            result = subprocess.run(
                [python_exe, "-c",
                 "from importlib.metadata import version; print(version('maafw'))"],
                capture_output=True, text=True, check=True, timeout=30,
            )
            if _install_output_matches(result.stdout, _MAAFW_REQUIRED_VERSION):
                # 若本进程此前已导入过旧版 maa，清除模块缓存，
                # 确保后续 from maa.agent... 加载的是新装版本
                import importlib
                importlib.invalidate_caches()
                for mod in [k for k in list(sys.modules) if k == "maa" or k.startswith("maa.")]:
                    del sys.modules[mod]
                print(f"[maanikke] ✅ maafw {_MAAFW_REQUIRED_VERSION} 安装成功")
                return True
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            pass
        print(f"[maanikke] ({label}) 安装命令成功但版本校验失败，可能是 VC 运行时或杀软问题")

    # ── 4. 所有策略失败 ──
    print(
        f"[maanikke] ❌ 所有安装策略均失败",
        f"[maanikke] 请手动执行: {python_exe} -m pip install maafw=={_MAAFW_REQUIRED_VERSION}",
        f"[maanikke] 如仍有问题请检查: 网络/VPN/杀毒软件/VC++ 运行时",
        sep="\n", file=sys.stderr,
    )
    return False


# =====================================================================
# 阶段3: custom 模块外部依赖预检
# =====================================================================
# custom action / reco 可能依赖第三方包（如 Pillow），
# 必须在 AgentServer.start_up() 之前全部就绪，否则任务中途才会报错。

_CUSTOM_DEPS = {
    "numpy": {
        "import_name": "numpy",
        "pip_name": "numpy",
        "used_by": "RotatedOCR / stagenum（图像数组与数值计算）",
    },
    "Pillow": {
        "import_name": "PIL",
        "pip_name": "Pillow",
        "used_by": "RotatedOCR / recodatebase / userecodatebase（图像处理）",
    },
    "StrEnum": {
        "import_name": "strenum",
        "pip_name": "StrEnum",
        "used_by": "maafw define（启动绑定）",
    },
    # 后续如有新依赖在此追加，格式相同
    # "opencv-python": {
    #     "import_name": "cv2",
    #     "pip_name": "opencv-python",
    #     "used_by": "XXX",
    # },
}


def _ensure_custom_deps() -> bool:
    """预检 custom 依赖；内置模式不联网，外部模式仅在显式允许时安装。"""
    import subprocess

    python_exe = sys.executable
    all_ok = True
    try:
        embedded_manifest = _load_embedded_manifest()
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"[maanikke] ❌ {exc}；请重新下载完整安装包", file=sys.stderr)
        return False

    for display_name, info in _CUSTOM_DEPS.items():
        import_name = info["import_name"]
        pip_name = info["pip_name"]
        used_by = info["used_by"]

        # ── 快速检查：模块是否可导入 ──
        try:
            __import__(import_name)
            if _IS_EMBEDDED_RUNTIME:
                from importlib.metadata import version, PackageNotFoundError
                try:
                    installed_ver = version(pip_name)
                except PackageNotFoundError:
                    installed_ver = ""
                expected_ver = embedded_manifest["dependencies"][display_name]
                if not _check_embedded_version(installed_ver, expected_ver):
                    print(
                        f"[maanikke] ❌ 内置依赖 {display_name} 版本不匹配: 期望 {expected_ver}，实际 {installed_ver or '未知'}；请重新下载完整安装包",
                        file=sys.stderr,
                    )
                    all_ok = False
                    continue
            print(f"[maanikke] ✓ {display_name} 已就绪 ({used_by})")
            continue
        except ImportError as exc:
            if not _auto_install_allowed(_IS_EMBEDDED_RUNTIME, os.environ):
                if _IS_EMBEDDED_RUNTIME:
                    print(f"[maanikke] ❌ 内置依赖 {display_name} 无法导入: {exc}；请重新下载完整安装包", file=sys.stderr)
                else:
                    print(f"[maanikke] ❌ 依赖 {display_name} 未安装；外部 Python 修复需设置 MAANIKKE_ALLOW_AUTO_INSTALL=1", file=sys.stderr)
                all_ok = False
                continue
            print(f"[maanikke] ⚠ {display_name} 未安装 ({used_by})，尝试自动安装...")

        # ── 安装（直连 → 清华镜像回退） ──
        strategies = [
            ("直连 PyPI", [python_exe, "-m", "pip", "install", pip_name]),
            ("清华镜像", [python_exe, "-m", "pip", "install", pip_name,
                          "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"]),
        ]
        installed = False
        for label, cmd in strategies:
            print(f"[maanikke]   尝试 ({label})...")
            try:
                subprocess.check_call(cmd, timeout=_PIP_INSTALL_TIMEOUT)
            except subprocess.TimeoutExpired:
                print(f"[maanikke]   ({label}) 超过 {_PIP_INSTALL_TIMEOUT}s 未完成")
                continue
            except subprocess.CalledProcessError:
                print(f"[maanikke]   ({label}) 失败")
                continue
            # 验证（先刷新导入缓存，否则同进程内可能看不到刚装的包）
            import importlib
            importlib.invalidate_caches()
            try:
                __import__(import_name)
                print(f"[maanikke] ✓ {display_name} 安装成功 ({label})")
                installed = True
                break
            except ImportError:
                print(f"[maanikke]   ({label}) 安装命令完成但导入失败")

        if not installed:
            print(
                f"[maanikke] ❌ {display_name} 安装失败",
                f"[maanikke]   用途: {used_by}",
                f"[maanikke]   手动安装: {python_exe} -m pip install {pip_name}",
                sep="\n", file=sys.stderr,
            )
            all_ok = False

    return all_ok


# =====================================================================
# 阶段4: 主函数
# =====================================================================


def main():
    # --- 校验 maafw（仅外部 Python 可显式启用自动安装） ---
    if not _ensure_maafw():
        print("[maanikke] maafw 环境未就绪，Agent 无法启动", file=sys.stderr)
        sys.exit(1)

    # --- 预检 custom 模块外部依赖（numpy / Pillow 等） ---
    if not _ensure_custom_deps():
        print("[maanikke] custom 模块依赖未就绪，Agent 无法启动", file=sys.stderr)
        sys.exit(1)

    # --- 参数校验与诊断 ---
    print(f"[maanikke] sys.argv = {sys.argv}", flush=True)

    # --- 从命令行获取 socket_id（MAA 主进程传入的 IPC 标识） ---
    # MFAA 实际传参: python -u main.py <id>（仅位置参数 socket_id，已实证）；
    # GUI 日志 "Agent 启动命令：... socket_id=<id> instance_id=..." 中的
    # key=value 部分只是日志展示，不在 argv 中。
    # 保留 socket_id= 前缀解析作为兼容兜底（其他 Client 可能以此形式传参）。
    socket_id = ""
    for arg in sys.argv[1:]:
        if arg.startswith("socket_id="):
            socket_id = arg.split("=", 1)[1]
            break
    if not socket_id and len(sys.argv) >= 2:
        socket_id = sys.argv[1]
    if not socket_id:
        print("[maanikke] 用法: python main.py <socket_id>", file=sys.stderr)
        sys.exit(1)
    if "=" in socket_id:
        print(f"[maanikke] ⚠ socket_id 格式可疑（含 '='），可能解析错误: {socket_id!r}",
              file=sys.stderr)
    print(f"[maanikke] 解析 socket_id = {socket_id!r}", flush=True)

    # --- 启动 agent 运行时 ---
    from agent_runtime import run_agent
    run_agent(project_root_dir=project_root_dir, socket_id=socket_id)


if __name__ == "__main__":
    main()
