# Agent 运行时内置与协议 9 升级实施记录

> 本文记录 v3.0.0 的内置 Python 交付，以及 2026-12-31 将 MFAA 主程序、原生运行时和内置 Agent 统一至 MaaFramework 6.0.0 / 协议 9 的当前基线。历史协议 7/8 验收只保留时间语义，不再代表当前版本。

## 1. 当前交付结果

- `interface.json` 使用 `agent.child_exec = "python/python.exe"`；MFAA 直接启动项目内置 Agent。
- 内置 Python 3.14.7 与全部 Python 依赖位于项目 `python/`，不依赖系统 Python、PATH、用户 site-packages 或首次启动下载。
- 内置 `maafw` 为 **6.0.0 / Agent 协议 9**；MFAA 主程序为 **2.17.1**，原生运行时同为 **6.0.0 / 协议 9**。
- MPE 官方 2.3.0 的 `mfwVersion=6.1.0-rc.1` 也使用协议 9；本机旧 mpelb 2.0.1 必须先升级，不能继续连接协议 9 Agent。
- v3.0.0 起内置 Python；v3.0.6 起 MFAA 2.17.1、`maafw==6.0.0` 与 Agent 协议 9 成套生效。v3.0.6 之前的任意版本（包括 v3.0.0–v3.0.5）升级必须重新下载完整安装包，不再支持只替换 `agent/`、`resource/`、`interface.json` 三件套。

## 2. 锁定依赖与原生组件

| 组件 | 当前版本 |
|---|---|
| Python | 3.14.7 embeddable |
| maafw / Agent 协议 | 6.0.0 / 9 |
| numpy | 2.5.3 |
| Pillow | 12.3.0 |
| StrEnum | 0.4.15 |
| MFAA 官方组件来源 | MFAAvalonia 2.17.1 Windows x64 |
| MFAA 原生 MaaFramework | 6.0.0 / 协议 9 |
| managed MaaFramework.Binding | 与官方 MFAA 2.17.1 包逐字节一致 |

`tools/pyruntime/runtime-lock.json` 固定 Python 与 wheel 的 URL、SHA256、ABI 和 Agent DLL 集。`tools/mfaruntime/runtime-lock.json` 固定 MFAA 官方 ZIP、允许替换的组件及必需文件；更新器处理：

- `runtimes/win-x64/native/`；
- 完整官方 `libs/`（含 AgentBinary 与 managed Binding）；
- `plugins/win-x64/`；
- `MFAAvalonia.exe → MaaNikke.exe`；
- `MFAAvalonia.dll`、`MFAAvalonia.deps.json`、`MFAAvalonia.runtimeconfig.json`；
- `libloader.dll`。

不得手工混配主程序和 DLL，也不得用项目框架覆盖 MPE 自管理的 `%LOCALAPPDATA%/mpelb/runtime`。

## 3. 构建与更新

在项目根执行：

```bash
python -B tools/pyruntime/build_python_runtime.py --target <目标目录>
python -B tools/mfaruntime/update_mfa_runtime.py --target <目标目录> --backup-dir <目标目录>/temp/mfaruntime-backup
```

已有经过校验的缓存时可加 `--offline`。两个工具都在 staging 中完成路径安全检查、必需文件检查和版本自检后才安装；MFAA 更新器还保留旧组件备份，并在替换失败时回滚。更新器与同步脚本会先拒绝目标目录内正在运行的 MaaNikke/python，不会强杀进程；回滚时清理与备份恢复分别执行，部分删除失败也不能阻断恢复。`python/` 与 MFAA 目录不得采用新旧文件混合覆盖。

## 4. Agent 启动策略

- **内置模式**：严格校验解释器、运行时清单、`maafw==6.0.0`、协议 9、GUI 6.0 系列以及 numpy/Pillow/StrEnum 版本；核验实际 AgentServer DLL 的路径与 `MaaVersion()`，即使设置 `MAANIKKE_ALLOW_AUTO_INSTALL=1` 也不会 pip。
- **外部 Python 回滚**：只接受协议 9 的 maafw 6.0.x；默认只校验，显式 `MAANIKKE_ALLOW_AUTO_INSTALL=1` 才允许旧 pip 修复逻辑。所有模式都会清除外部 `MAAFW_BINARY_PATH`，并在 custom 注册与 IPC 前核验 AgentServer DLL 路径和版本；5.x 与尚未确认协议的其他版本均失败。
- 损坏的内置运行时提示重新下载完整包，不在用户侧补装依赖。

## 5. 发版与升级

发版按运行时是否变化分为双模式：`tools/pyruntime/` 或 `tools/mfaruntime/` 有变化时，先在构建目录运行 MFAA 更新器并按当前锁构建/校验 `python/`，再通过 `tools/mfaruntime/sync_release_runtime.py` 事务化同步三件套、MFAA 主程序/框架和 Python，发布完整包；只有 pipeline、custom、interface 业务变化时，只更新和同步 `agent/`、`resource/`、`interface.json`，保留现有运行时，但 zip 仍包含完整运行时，直接下载即可使用。即使锁没变，模板或安装目录的 Python/MFAA 基线校验失败也会切换为运行时修复流程；打包前必须再次通过构建目录与安装目录的一致性复检，任一环节失败都停止发版并先修复，禁止强行打包。复用模板 Python 前必须按当前锁做语义基线与隔离自检，旧协议或错依赖自动转入重建，不能只看清单自身是否一致。不能用旧三件套或旧模板文件覆盖新框架。完整 ZIP 必须同时包含内置 Python、运行时清单、AgentServer DLL 和协议 9 的 MFAA 组件；只更新三件套时也不重新安装这些运行时文件，但 ZIP 仍完整携带它们；运行时有变化的完整包校验后回写 3.x 模板，供后续业务发版复用。

## 6. 协议 9 验收证据

2026-12-31 实际完成：

- Python 协议守卫、构建与发版契约单测 **27/27** 通过；MFAA 更新器与发版同步事务单测 **15/15** 通过。
- 四种损坏运行时（缺 maa、错误 maafw、错误 numpy、缺清单）在中文空格路径下均离线失败，未调用 pip。
- 真实 AgentClient + AgentServer + Resource + Tasker + OCR + IPC：16 个 custom action、6 个 custom recognition 注册成功；正式 Pipeline 引用映射完整，`CheckDate` 与 `RotatedOCR` 均成功，原生 OCR 对照命中 `TEST`，score 0.999986。
- 验收宿主加载项目内 6.0.0 原生库；Agent 日志明确协议 9 和内置 `MaaAgentServer.dll` 路径。
- MFAA 更新器官方干跑与项目安装均报告 262 个组件文件；这些文件与官方 ZIP 逐项 SHA256 一致，原生 `MaaVersion()` 返回 `v6.0.0`。
- MFAA 日志报告程序 **v2.17.1**、原生 **v6.0.0**，正式资源加载成功；未在无游戏窗口时强行触发业务任务。
- MPE 官方 2.3.0 的协议 9 支持已核对源码版本；本机 mpelb 2.0.1 未终止、未升级，MPE 实机握手未验收。

## 7. 边界与回滚

- 静态帧验收只替代截图来源，不代表完整日常任务业务结果；真实 IPC 与 MFAA 启动日志分别记录，不能互相冒充。
- MFAA UI 内的 Agent 握手仍需在有游戏窗口时复测；MPE 调试链需先升级本机 mpelb。
- 未在全新 Windows VM、无管理员权限环境或杀软场景验证。
- 旧 Python 备份位于 `temp/python-backup-protocol8`，旧 MFAA 组件备份位于 `temp/mfaruntime-backup-protocol8`；验收结束前不要删除，回滚时成套恢复，不能新旧混配。
