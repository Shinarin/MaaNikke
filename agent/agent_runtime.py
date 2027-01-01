"""
核心编排 —— 精简版

职责：
  1. 动态导入并注册所有 custom action / reco / sink 模块
  2. 启动 AgentServer 并阻塞等待主进程调度

运行流程：
  main.py → bootstrap.py(路径初始化) → agent_runtime.run_agent() → AgentServer 生命周期
"""

import ctypes
import json
import os
import sys
import traceback


def _validate_agent_native(project_root_dir: str, maa_module, library) -> None:
    """Validate native DLL identity before custom registration or IPC starts."""
    embedded_home = os.path.join(project_root_dir, "python")
    embedded = os.path.normcase(os.path.dirname(sys.executable)) == os.path.normcase(embedded_home)
    if embedded:
        expected_lib = os.path.join(embedded_home, "Lib", "site-packages", "maa", "bin", "MaaAgentServer.dll")
    else:
        expected_lib = os.path.join(os.path.dirname(os.path.abspath(maa_module.__file__)), "bin", "MaaAgentServer.dll")
    actual_lib = str(library.agent_server_libpath or "")
    if os.path.normcase(os.path.realpath(actual_lib)) != os.path.normcase(os.path.realpath(expected_lib)):
        raise ValueError(f"AgentServer 原生库路径越界: {actual_lib} != {expected_lib}")

    native = library.agent_server()
    native.MaaVersion.restype = ctypes.c_char_p
    native.MaaVersion.argtypes = []
    raw_version = native.MaaVersion()
    actual_version = (raw_version.decode("utf-8") if raw_version else "").lstrip("vV")
    if embedded:
        with open(os.path.join(embedded_home, "maanikke-runtime.json"), encoding="utf-8") as stream:
            expected_version = json.load(stream)["maafw_version"].lstrip("vV")
        valid = actual_version == expected_version
    else:
        parts = actual_version.split(".")
        valid = len(parts) == 3 and all(part.isdigit() for part in parts) and parts[0] == "6" and parts[1] == "0"
    if not valid:
        raise ValueError(f"AgentServer 原生库版本与当前运行时基线不匹配: {actual_version or '未知'}")
    print(f"[maanikke] AgentServer 原生库: {actual_lib} (v{actual_version})")


def run_agent(project_root_dir: str, socket_id: str):
    """
    主运行函数。

    参数:
        project_root_dir: 项目根目录（resource/ 和 config/ 的父级）
        socket_id:       MAA 主进程传入的 IPC socket 标识
    """
    # ================================================================
    # 阶段1/2: 导入 MAA 核心模块 + custom 模块
    # 本模块由 main.py 以顶层模块方式导入（agent 目录已在 sys.path），
    # 直接使用绝对导入；失败时保留原始异常信息，便于定位真实原因
    # ================================================================
    try:
        from maa.agent.agent_server import AgentServer
        from maa.library import Library
        import maa

        _validate_agent_native(project_root_dir, maa, Library)
        import custom
    except (ImportError, OSError, ValueError, RuntimeError) as e:
        print(f"[maanikke] 导入模块或校验原生库失败: {e}", file=sys.stderr)
        print("[maanikke] 请使用同版本完整安装包；不要只替换三件套或混用其他原生库", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)

    custom.register_all()
    print("[maanikke] custom 模块注册完成")

    # ================================================================
    # 阶段3: 启动 AgentServer 生命周期
    # start_up:  连接到主进程的 IPC socket，返回 bool 表示成败
    # join:      阻塞当前线程，等待主进程下发任务并调度
    # shut_down: 主进程通知关闭后，清理资源
    # ================================================================
    try:
        print(f"[maanikke] socket_id: {socket_id}")
        if not AgentServer.start_up(socket_id):
            print("[maanikke] AgentServer.start_up() 失败！与主进程 IPC 握手未成功", file=sys.stderr)
            print("[maanikke] 可能原因: socket_id 与主进程不匹配、socket 被占用，"
                  "或内置 Agent 协议与 GUI 不兼容；请使用同版本完整安装包", file=sys.stderr)
            sys.exit(1)
        print("[maanikke] ===== Agent 就绪，已连接主进程 =====", flush=True)
        AgentServer.join()  # ★ 阻塞点 —— 此处等待主进程所有任务完成
        AgentServer.shut_down()
        print("[maanikke] AgentServer 已关闭")
    except Exception:
        # 运行时异常 —— 打印完整堆栈便于定位问题
        print("[maanikke] 运行过程中发生异常:", file=sys.stderr)
        traceback.print_exc()
        raise
