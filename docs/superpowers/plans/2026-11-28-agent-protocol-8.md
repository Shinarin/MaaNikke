# Agent Protocol 8 Upgrade Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将项目内置 Python Agent、MFAA 原生框架和 MPE 调试链统一到 MaaFramework 5.14.3 / Agent 协议 8，并完成真实 custom 验收。

**Architecture:** Python 运行时继续由现有锁文件独立构建；MFAA 组件由新的官方 ZIP 锁与选择性更新工具管理。先在临时目标验证，再替换项目内生成物，MFAA 与 MPE 共用同一内置 Agent。

**Tech Stack:** Python 3.14.7、maafw 5.14.3、MFAA 2.16.6 官方 Windows x64 组件、MaaFramework Agent 协议 8、unittest。

**Spec:** `docs/superpowers/specs/2026-11-28-agent-protocol-8-design.md`

## Global Constraints

- 只修改项目内文件与项目内生成的运行时，不修改系统 Python、MPE 或 LocalBridge。
- 不回退用户已有资源/Pipeline 改动，不提交、不 push、不发版。
- MFAA 不整体升级 GUI，只更新官方成套框架组件。
- 内置运行时禁止 pip；外部回滚仍须显式 `MAANIKKE_ALLOW_AUTO_INSTALL=1`。
- 所有临时下载、测试和备份均放在项目 `temp/` 下，验收后清理。

## Review Focus

- 非官方或损坏 ZIP/wheel 必须被 SHA256 拒绝；对应 Task 1、2 的缓存测试。
- ZIP 路径穿越或包外文件不得写入；对应 Task 2 的选择性提取测试。
- 旧协议 7 或错误内置版本必须在 IPC 前离线失败；对应 Task 1 的守卫与失败态测试。
- 框架替换不得覆盖配置、资源和其他程序文件；对应 Task 2 的临时目标测试。
- 仅握手成功不代表 custom 可用；Task 3 必须执行真实 action、recognition 和 OCR。

---

### Task 1: 内置 Python 与 Agent 协议守卫

**Files:**
- Modify: `tools/pyruntime/runtime-lock.json`
- Modify: `tools/pyruntime/build_python_runtime.py`
- Modify: `agent/main.py`
- Modify: `tools/pyruntime/test_build_python_runtime.py`
- Modify: `tools/pyruntime/test_agent_bootstrap.py`
- Modify: `tools/pyruntime/smoke_failure_states.py`

**Interfaces:**
- Produces: `python/maanikke-runtime.json`，字段为 `maafw_version=5.14.3`、`agent_protocol=8`、`gui_maafw_series=5.14`。
- Produces: `_check_installed_version(ver: str) -> tuple[bool, str]`，外部模式接受协议 8 的 5.13～5.16。

- [ ] **Step 1: 更新测试预期并确认旧实现失败。** 测试协议 8 锁被旧实现拒绝、5.14.3 外部版本被拒绝；运行两个 unittest 文件，确认出现预期 FAIL。
- [ ] **Step 2: 更新版本常量与锁。** maafw wheel 固定为 `maafw-5.14.3-py3-none-win_amd64.whl`，SHA256 为 `5fcd48d85b2110150f19848da777564abe64e4ca64966704cb8dec948d243ce5`；其余依赖不变。
- [ ] **Step 3: 重跑单元测试。** 预期协议 7、错误内置版本、非法版本均失败，合法协议 8 版本通过，自动安装规则不变。
- [ ] **Step 4: 构建到临时目标并自检。** 执行 `build_python_runtime.py --target temp/protocol8-python`，确认隔离导入、数值/图像运算和 AgentServer DLL 加载通过，再整体替换项目 `python/`。
- [ ] **Step 5: 运行损坏运行时失败态。** 缺 maa、错误 maafw/numpy 版本、缺清单均须在中文空格路径下离线失败且无 pip。

### Task 2: MFAA 官方框架组件更新工具

**Files:**
- Create: `tools/mfaruntime/runtime-lock.json`
- Create: `tools/mfaruntime/update_mfa_runtime.py`
- Create: `tools/mfaruntime/test_update_mfa_runtime.py`
- Modify: `.gitignore`

**Interfaces:**
- Consumes: MFAA 2.16.6 官方 `MFAAvalonia-v2.16.6-win-x64.zip`，SHA256 `01c5bd3747c50e1d302a69e4c5b728b956e4b3ede5eedfdb19afe546de072313`。
- Produces: `update_mfa_runtime(lock_path: Path, target: Path, cache_dir: Path, offline: bool, backup_dir: Path) -> dict`。
- Produces: 项目 `runtimes/win-x64/native/`、`libs/MaaAgentBinary/` 和官方包内对应的 `MaaFramework.Binding*.dll`，不触碰其他路径。

- [ ] **Step 1: 编写失败测试。** 覆盖协议/version 基线拒绝、SHA256 不匹配、ZIP 穿越、只允许白名单目标、临时目标保留无关文件。
- [ ] **Step 2: 实现锁加载、下载校验和选择性提取。** 所有解包先进入 staging；用暂存 `MaaFramework.dll` 的 `MaaFrameworkVersion()` 验证 5.14.3 后才允许安装。
- [ ] **Step 3: 实现备份与失败回滚。** 替换前把被替换组件复制到指定 `backup_dir`；任何替换异常都恢复旧组件，测试通过后才清理备份。
- [ ] **Step 4: 在临时目标运行官方包更新。** 验证原生版本、必需 DLL、AgentBinary 和 managed Binding 均齐全，无关哨兵文件不变。
- [ ] **Step 5: 更新项目框架并运行单元测试。** 预期项目原生版本为 5.14.3，测试全绿，备份位于 `temp/`。

### Task 3: 双宿主真实验收与发版接线

**Files:**
- Modify: `tools/pyruntime/smoke_agent_pipeline.py`（仅在宿主路径断言需要时）
- Modify: `.kimi-code/skills/maanikke-release/SKILL.md`
- Modify: `MPEsimple.txt`
- Modify: `README.md`
- Modify: `DEVELOPMENT.md`
- Modify: `AGENTS.md`
- Modify: `docs/dev/embedded-python-plan.md`
- Modify: `DEVLOG.md`

**Interfaces:**
- Consumes: Task 1 的内置 Agent 与 Task 2 的 MFAA 原生框架。
- Produces: 后续完整包构建时自动更新 MFAA 框架的固定步骤。

- [ ] **Step 1: 运行真实 Pipeline custom 验收。** 使用协议 8 宿主和项目内置解释器，验证 16 个 action、6 个 recognition 注册、CheckDate、RotatedOCR、原生 OCR 和实际内置 DLL 路径。
- [ ] **Step 2: 验证 MFAA 链。** 启动项目 MFAA，确认日志报告 MaaFramework 5.14.3，并由内置 Agent 完成握手及安全 custom 节点；不得执行购买、战斗确认等资源消耗动作。
- [ ] **Step 3: 验证 MPE 链。** 用当前 LocalBridge 5.16.1 启动 `python/python.exe`，确认协议 8 握手和安全 custom 节点成功。
- [ ] **Step 4: 接入发版流程并更新文档。** 构建目录和同步目录都必须使用同一 MFAA 更新工具；文档明确协议 8 / 5.14.3 基线，MPE 不再需要独立 `.venv-mpe`。
- [ ] **Step 5: 全量回归与清理。** 运行 pyruntime、mfaruntime、nodechecklist、stagenum 测试及 JSON 解析、`git diff --check`；删除不再需要的临时缓存、测试目录和旧框架备份，保留用户原有改动。

### Task 4: 最终审查

**Files:**
- Review: 本计划涉及的全部文件及 `git status --short`。

- [ ] **Step 1: 核对交付边界。** 确认没有系统 Python 改动、项目外文件改动、提交或发布行为。
- [ ] **Step 2: 核对版本一致性。** 锁文件、生成清单、Agent 日志、MFAA 原生版本和文档均指向 5.14.3 / 协议 8。
- [ ] **Step 3: 汇总验证证据与未覆盖项。** 明确真实 MFAA/MPE 验证范围，不把静态帧测试宣称为完整游戏日常任务验收。
