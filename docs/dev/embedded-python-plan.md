# Agent 运行时内置与协议 8 升级实施记录

> 本文记录 v3.0.0 的内置 Python 交付，以及 2026-11-28 将 MFAA、MPE 和 Agent 统一至协议 8 的最终基线。历史协议 7 记录已被当前实现取代。

## 1. 当前交付结果

- `interface.json` 使用 `agent.child_exec = "python/python.exe"`；MFAA 与 MPE 均直接启动同一内置 Agent。
- 内置 Python 3.14.7 与全部 Python 依赖位于项目 `python/`，不依赖系统 Python、PATH、用户 site-packages 或首次启动下载。
- 内置 `maafw` 为 **5.14.3 / Agent 协议 8**；MFAA 原生运行时同为 **5.14.3 / 协议 8**。
- MPE LocalBridge 当前为 **5.16.1 / 协议 8**，与内置 Agent 的版本号不同但协议一致，可以正常握手。
- v3.0.0 及之后版本必须重新下载完整安装包，不再支持只替换 `agent/`、`resource/`、`interface.json` 三件套。

## 2. 锁定依赖与原生组件

| 组件 | 当前版本 |
|---|---|
| Python | 3.14.7 embeddable |
| maafw / Agent 协议 | 5.14.3 / 8 |
| numpy | 2.5.3 |
| Pillow | 12.3.0 |
| StrEnum | 0.4.15 |
| MFAA 官方组件来源 | MFAAvalonia 2.16.6 Windows x64 |
| MFAA 原生 MaaFramework | 5.14.3 / 协议 8 |
| managed MaaFramework.Binding | 5.10.0（与官方包逐字节一致） |

`tools/pyruntime/runtime-lock.json` 固定 Python 与 wheel 的 URL、SHA256、ABI 和 Agent DLL 集。`tools/mfaruntime/runtime-lock.json` 固定 MFAA 官方 ZIP、允许替换的组件及必需文件；更新器只处理：

- `runtimes/win-x64/native/`（目录整体替换）；
- `libs/MaaAgentBinary/`（目录整体替换）；
- `libs/MaaFramework.Binding.dll`；
- `libs/MaaFramework.Binding.Native.dll`。

不得手工混配 DLL，也不得用项目框架覆盖 MPE 自管理的 `%LOCALAPPDATA%/mpelb/runtime`。

## 3. 构建与更新

在项目根执行：

```bash
python -B tools/pyruntime/build_python_runtime.py --target <目标目录>
python -B tools/mfaruntime/update_mfa_runtime.py --target <目标目录> --backup-dir <目标目录>/temp/mfaruntime-backup
```

已有经过校验的缓存时可加 `--offline`。两个工具都在 staging 中完成路径安全检查、必需文件检查和版本自检后才安装；MFAA 更新器还保留旧组件备份，并在替换失败时回滚。`python/` 与 MFAA 目录不得采用新旧文件混合覆盖。

## 4. Agent 启动策略

- **内置模式**：严格校验解释器、运行时清单、`maafw==5.14.3`、协议 8、GUI 5.14 系列以及 numpy/Pillow/StrEnum 版本；清除外部 `MAAFW_BINARY_PATH`，核验实际 AgentServer DLL 位于当前项目 `python/`，即使设置 `MAANIKKE_ALLOW_AUTO_INSTALL=1` 也不会 pip。
- **外部 Python 回滚**：只接受协议 8 的 maafw 5.13～5.16；默认只校验，显式 `MAANIKKE_ALLOW_AUTO_INSTALL=1` 才允许旧 pip 修复逻辑。协议 7 与 6.x 均在 IPC 前失败。
- 损坏的内置运行时提示重新下载完整包，不在用户侧补装依赖。

## 5. 发版与升级

发版先在构建目录运行 `tools/mfaruntime/update_mfa_runtime.py`，避免旧模板重新带入协议 7；再构建并注入 `python/`。同步目录使用 `tools/mfaruntime/sync_release_runtime.py`，先验证构建、暂存与备份，再事务化替换三件套、MFAA 框架和 Python，失败逐项回滚。不能用旧三件套或旧模板 DLL 覆盖新框架。ZIP 必须同时包含内置 Python、运行时清单、AgentServer DLL 和协议 8 的 MFAA 原生组件。

## 6. 最终验收证据

2026-11-28 实际完成：

- Python 构建/启动/身份单测共 **17/17** 通过；MFAA 更新器单测 **7/7**、发版同步事务单测 **4/4** 通过。真实同步干跑覆盖 9 类组件，目标原生 DLL 与 Python 清单均为 5.14.3 / 协议 8。
- 四种损坏运行时（缺 maa、错误 maafw、错误 numpy、缺清单）在中文空格路径下均离线失败，未调用 pip。
- 真实 AgentClient + Resource + Tasker + OCR + IPC：16 个 custom action、6 个 custom recognition 注册成功；正式资源映射完整，`CheckDate` 与 `RotatedOCR` 均成功，原生 OCR 对照命中 `TEST`，score 0.999986。
- 验收宿主和 Agent 均加载项目内 5.14.3 原生库；Agent 日志明确协议 8 和内置 `MaaAgentServer.dll` 路径。
- MFAA v2.16.2 日志报告原生 **v5.14.3**，内置 Agent 握手成功，并在正式任务中执行 `ResetCount`。
- MPE LocalBridge 2.1.3 / MaaFramework 5.16.1 显示 `connected` 与“agent 连接测试通过”；`logineventreward_reset` 的 `action-only` 运行为 `completed`，失败 0。
- MFAA 更新器官方干跑报告 99 个文件，项目原生 `MaaVersion()` 返回 `v5.14.3`；两个 managed Binding DLL 与官方包 SHA256 一致。

## 7. 边界与回滚

- 静态帧验收只替代截图来源，不代表完整日常任务业务结果；MFAA 的真实握手和 custom 证据来自用户手动启动的正式任务，不把临时 `Protocol8Smoke` 宣称为已执行。
- 未在全新 Windows VM、无管理员权限环境或杀软场景验证。
- 旧 Python 与旧 MFAA 组件备份只保留到验收结束，清理后可通过锁定 URL 和 SHA256 重新构建旧基线；当前版本不回退到协议 7。
