# Agent 协议 8 统一升级设计

日期：2026-11-28

## 目标与约束

将 MFAA 正式运行链与 MPE 调试链统一到 Agent 协议 8，消除内置 `maafw 5.12.2 / 协议 7` 与 MPE LocalBridge 的握手失败。只修改项目内文件和项目内生成的运行时，不修改系统 Python，不回退用户已有的资源与 Pipeline 改动，不提交、不 push、不发版。

## 方案选择

- 不采用 5.16.1 全套升级：MFAA 2.16.6 官方项目仍引用 `Maa.Framework.Runtimes 5.14.3`，直接升至 5.16.1 会扩大宿主兼容面。
- 采用 **MaaFramework 5.14.3 / Agent 协议 8**：MFAA 官方运行时基线是 5.14.3；MPE LocalBridge 5.16.1 使用协议 8，且本机 2026-11-28 07:48 的原生日志已证明它接受 `maafw 5.14.3 / 协议 8`。
- 不保留协议 7/8 双环境：用户明确要求全部升级，双环境只会延长配置分裂。

自动执行模式下按上述推荐方案继续；这是实施选择，不视为用户另行同意了其他扩展改动。

## 实施范围

1. 内置 Python 保持 Python 3.14.7、numpy、Pillow、StrEnum 不变，仅将 `maafw` 锁到 5.14.3；运行时清单改为协议 8、GUI 5.14 系列。
2. Agent 启动守卫改为内置 5.14.3 严格校验；外部回滚只接受已确认协议 8 的 5.13～5.16 版本，仍默认禁止 pip。
3. 新增可复现的 MFAA 框架更新锁与提取工具，固定 MFAA 2.16.6 Windows x64 官方 ZIP 的 URL 和 SHA256。只更新官方包中的 MaaFramework 原生运行时、AgentBinary 及 managed Binding 组件，不覆盖项目配置、资源、Pipeline 或业务程序。
4. 更新工具先在与项目隔离的项目内临时目录完成下载校验、路径安全检查和 DLL 版本自检，再替换项目运行时；保留旧框架备份直到验收结束。
5. 发版流程改为在构建目录执行同一 MFAA 框架更新工具，避免旧模板重新引入协议 7；同步目录也使用相同框架基线。
6. 更新 MPE 说明、开发文档、常驻项目说明和 DEVLOG。MPE 与 MFAA 均直接使用项目内置 `python/python.exe`，旧 `.venv-mpe` 不再作为用户的必要配置。

## 验证与回退

- 先让旧协议守卫测试按新预期失败，再更新实现。
- 构建工具单元测试、隔离运行时自检、损坏缓存与缺失文件失败态必须通过。
- 使用真实 AgentClient、Resource、Tasker、OCR、IPC 和 custom 类验收协议 8；静态帧只替代截图来源，不 mock custom 行为。
- MFAA 原生目录必须实际报告 5.14.3，并验证真实 Agent 握手与 custom 调用。
- MPE LocalBridge 5.16.1 必须实际接受内置 Agent 5.14.3，并执行至少一个安全 custom 流程。
- 旧 MFAA 框架备份仅在全部验收通过后清理；若宿主验证失败，恢复旧原生框架并保留已确认的其他改动，报告阻塞点。

## 非目标

不升级 MFAA GUI 主程序，不更新 MPE 或系统级 LocalBridge，不升级系统 Python，不改 Pipeline 业务行为，不执行 Release 流程。
