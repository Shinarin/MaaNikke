# MaaNikke 开发日志（DEVLOG）

> 本文件记录对项目的每一次改动留痕，面向开发者。
> 用户向更新日志在 `resource/announcement/Changelog.md`，仅发版时由发版流程写入。
>
> **记录规则：**
> - 每次改动项目（代码 / pipeline / 配置 / 文档）后，在 `## [未发布]` 区追加一条，**新内容在上、旧内容在下**。
> - 条目格式：`- YYYY-MM-DD [类型] 简述（涉及：文件/模块）`；类型：新增 / 修复 / 优化 / 文档 / 调查。
> - 普通 push 不动本文件。
> - **仅在执行完整发版流程（push + Release）时**：把 `[未发布]` 区封存为 `## vX.Y.Z - 日期` 版本线，并在其上方重建空的 `[未发布]` 区（由 maanikke-release skill 执行）。
> - 发版时，未发布区条目会被过滤改写（剔除代码 / 文档 / 调查类内部条目，只保留用户可感知的内容）并与用户提供的 changelog 合并，按 Changelog.md 既有格式写入其顶部。

---

## [未发布]

---

## v3.0.7 - 2027-01-02

- 2027-01-02 [优化] ArkGuardian 与 IceDragonSaga 调整 Event 11 返回分支和活动入口等待；ArkGuardian 补充 1-11 重复关卡与 NOSIGNAL 识别变体，并调整兜底节点重试次数（涉及：resource/base/pipeline/task/limitedevent/ArkGuardian.json、resource/base/pipeline/task/limitedevent/IceDragonSaga.json）
- 2027-01-02 [优化] 每日免费商店扩大刷新按钮识别范围，增加非刷新确认弹窗的反向判断并调整领取入口 JumpBack 分支（涉及：resource/base/pipeline/task/freeshopdaily.json）
- 2027-01-02 [优化] Pass 奖励领取更新 3pass 模板并新增 3pass2 识别变体，调整红点 ROI、阈值和重复点击次数（涉及：resource/base/image/3pass.png、resource/base/image/3pass2.png、resource/base/pipeline/task/claimpassreward.json）
- 2027-01-02 [优化] redpoint 与 redpoint2 模板保留中心红点和外围白圈、透明化外部背景并移除杂色，保持原始像素尺寸及文件字节大小不变（涉及：resource/base/image/redpoint.png、resource/base/image/redpoint2.png）
- 2027-01-02 [修复] 联盟突袭补充“已超过进入次数”和常驻 0/3 识别，在选 Boss 后及战斗节点自循环前优先返回主页，避免次数耗尽后重复点击直至超时（涉及：resource/base/pipeline/task/lianmengtuxi.json）

---

## v3.0.6 - 2027-01-01

- 2027-01-01 [新增] 登录活动奖励新增“没有可领取的奖励”处理、每日扭蛋流程与 0/3 分支，调整奖励确认、返回与关闭点击节点（涉及：resource/base/pipeline/task/loginrewards.json）
- 2027-01-01 [优化] IceDragonSaga 更新 Hard 入口、Story 2 Hard 重复模板并新增 Story 2 Hard 无权限模板，调整成就奖励领取节点与分支（涉及：resource/base/pipeline/task/limitedevent/IceDragonSaga.json、resource/base/image/limitedevent/IceDragonSaga/）
- 2027-01-01 [优化] ArkGuardian 仿照 IceDragonSaga 增加普通关卡 stagematch 兜底、Event 11 OCR/返回兜底与快速战斗“关卡信息”自循环复检；Event 11 专属关卡文字预留待填（涉及：resource/base/pipeline/task/limitedevent/ArkGuardian.json）
- 2027-01-01 [优化] ArkGuardian 限时活动改由 newflavor 派生，替换原 IceDragonSaga 派生 Pipeline 与 10 张旧模板，完成 214 处任务名替换并复制 7 张新模板，保留现有 Interface 注册与商店选项（涉及：resource/base/pipeline/task/limitedevent/ArkGuardian.json、resource/base/image/limitedevent/ArkGuardian/）
- 2026-12-31 [优化] 发版流程改为运行时双模式：tools/pyruntime 或 tools/mfaruntime 有变化时发布并完整同步 Python/MFAA 与三件套，仅 pipeline/custom/interface 业务变化时只更新和同步 agent/resource/interface.json，zip 始终为完整可用包；安装目录或模板基线校验失败会先修复运行时，打包前最终一致性复检失败即停止发版，完整包校验后回写 3.x 模板，附完整 zip 的真实打包契约测试（涉及：.kimi-code/skills/maanikke-release/SKILL.md、tools/pyruntime/test_release_contract.py、docs/dev/embedded-python-plan.md）
- 2026-12-31 [修复] 独立审查补齐协议 9 发版与运行安全：复用 Python 按当前锁做语义基线校验且旧协议自动重建，所有发版分支完整事务同步；Agent 在 custom 注册与 IPC 前核验原生 DLL 路径和 MaaVersion 并清除外部路径覆盖；锁内 artifact 文件名禁止越界，更新/同步增加目标进程预检与部分删除后的回滚恢复，v3.0.6 之前版本完整包升级提示统一（涉及：agent/、tools/pyruntime/、tools/mfaruntime/、.kimi-code/skills/maanikke-release/SKILL.md、README.md、DEVELOPMENT.md、AGENTS.md、docs/dev/embedded-python-plan.md）
- 2026-12-31 [优化] MFAA 主程序升级至 2.17.1，内置 Agent 与原生运行时统一至 MaaFramework 6.0.0 / Agent 协议 9，双运行时锁、版本守卫、完整 MFAA 组件及发版同步同步更新；27 项 Python 单测、15 项 MFAA 单测、4 种损坏失败态、真实 IPC 16 action/6 recognition、CheckDate/RotatedOCR/原生 OCR 与 262 个官方组件哈希验收通过；MFAA 启动与资源加载已验证，MPE 官方 2.3.0 已确认支持协议 9，本机旧 MPE 未升级未验收（涉及：agent/main.py、tools/pyruntime/、tools/mfaruntime/、python/、runtimes/、libs/、plugins/、MFAA 主程序文件、docs/、README.md、DEVELOPMENT.md、AGENTS.md、MPEsimple.txt、.kimi-code/skills/maanikke-release/SKILL.md）
- 2026-12-31 [优化] 移除已过期的 LiecauseRecoil 限时活动残留 Pipeline 与 9 张专属模板图；Interface 原本已无该活动注册，历史更新日志保持归档记录（涉及：resource/base/pipeline/task/limitedevent/LiecauseRecoil.json、resource/base/image/limitedevent/LiecauseRecoil/）

- 2026-12-31 [新增] 由 IceDragonSaga 派生 ArkGuardian 限时活动，完成 285 处任务名替换并复制 10 张模板图，interface 同时保留 IceDragonSaga 与 ArkGuardian 注册（涉及：resource/base/pipeline/task/limitedevent/ArkGuardian.json、resource/base/image/limitedevent/ArkGuardian/、interface.json）

- 2026-12-27 [优化] 移除已过期的 CoinsInRush 限时活动任务注册、Pipeline 与专属模板图，保留共享商店兑换选项供 IceDragonSaga 使用（涉及：interface.json、resource/base/pipeline/task/limitedevent/CoinsInRush.json、resource/base/image/limitedevent/CoinsInRush/）

---

## v3.0.5 - 2026-12-27

- 2026-12-27 [优化] IceDragonSaga 更新 Story 2 进入与重复关卡模板，调整奖励页为成就奖励领取流程，补充关卡重复标识的 OCR 变体（涉及：resource/base/pipeline/task/limitedevent/IceDragonSaga.json、resource/base/image/limitedevent/IceDragonSaga/）
- 2026-12-27 [修复] 道具商店躯体标签商店购买弹窗的 MAX 按钮由 OCR 改为模板图片识别确认、按固定坐标 [759,432,37,21] 点击，修复灰字 MAX 无法识别导致的 bodytagshoppay 超时失败（涉及：resource/base/pipeline/task/freeshopdaily.json、resource/base/image/freeshopdaily/bodytagshopmax.png）
- 2026-12-22 [优化] 将 MXU 仿真业务内容从 3.0.2 同步至 3.0.4：更新 24 个任务、27 份 Pipeline、772 个节点和 112 张引用图片，加入 IceDragonSaga 并移除 GoddessFall，保留 MXU 配置、运行时与子会话适配；新增活动分组回归测试，16 个单测及 8 步验收通过（涉及：C:\other\MaaNikke_MXU_simulation、DEVLOG.md）
- 2026-12-22 [优化] 复核 Everything-Maa 官方 0.2.0（13 个 Skill 共 50 个文件一致）；MaaMCP 升级至 1.3.0，create-maa-project 固定在最后支持 MCP 的 3.9.2，改用 npx 启动并禁止自动跳转 4.x；双 MCP 握手、工具清单与只读调用通过（涉及：.kimi-code/mcp.json、DEVLOG.md）
- 2026-12-18 [文档] 发版流程按内置 python/ 构建来源是否变更分支：有变更时清理构建副本旧运行时并重建替换、完整同步；无变更时复用模板运行时且仅同步 interface、agent、resource 三件套（涉及：.kimi-code/skills/maanikke-release/SKILL.md）

---

## v3.0.4 - 2026-12-18

- 2026-12-18 [优化] CoinsInRush 更新 Hard 入口与 Story 2 Hard 重复关卡模板，新增 Story 2 Hard 无权限模板，调整活动入口识别顺序并补充 claimpassreward 异常回退（涉及：resource/base/pipeline/task/limitedevent/CoinsInRush.json、resource/base/image/limitedevent/CoinsInRush/）
- 2026-12-18 [优化] 循环室 intocompound 移除 5 次重复点击，post_wait_freezes 调整为 1000，并新增 timeout 60000（涉及：resource/base/pipeline/task/looproomandsync.json）
- 2026-12-18 [优化] 限时活动商店示例默认禁用红眼盒子 2h 节点，用户选项仍可显式启用（涉及：resource/base/pipeline/task/example/limitedevent.json）

- 2026-12-16 [新增] 由 CoinsInRush 派生 IceDragonSaga 限时活动，完成 269 处任务名替换并复制 10 张模板图；interface 保留 CoinsInRush、新增 IceDragonSaga、移除 GoddessFall，同时删除 GoddessFall 旧 Pipeline（涉及：resource/base/pipeline/task/limitedevent/IceDragonSaga.json、resource/base/pipeline/task/limitedevent/GoddessFall.json、resource/base/image/limitedevent/IceDragonSaga/、interface.json）

- 2026-12-16 [修复] 模拟室新增超频新赛季弹窗处理节点 simroom_newseason / simroom_newseason_confirm，并加入 intosimroom、intosimroom2 的 next 候选，避免 intosimroom 超时失败（涉及：resource/base/pipeline/task/simroom.json）

- 2026-12-14 [文档] 明确完整安装包提醒仅针对 3.0.0 之前的版本升级，同步 3.x 更新日志、安装说明与发版规则（涉及：resource/announcement/Changelog.md、README.md、AGENTS.md、.kimi-code/skills/maanikke-release/SKILL.md）

---

## v3.0.3 - 2026-12-14

- 2026-12-14 [优化] CoinsInRush 更新 Story 2 进入关卡模板图（涉及：resource/base/image/limitedevent/CoinsInRush/CoinsInRush_story2_into.png）
- 2026-12-14 [优化] CoinsInRush 与 GoddessFall 移除活动入口的 checkintoeventreturn ResetCount 自定义动作（涉及：resource/base/pipeline/task/limitedevent/CoinsInRush.json、resource/base/pipeline/task/limitedevent/GoddessFall.json）
- 2026-12-14 [优化] 联盟突袭 intoraid 节点 post_wait_freezes 由 2000 调整为 0（涉及：resource/base/pipeline/task/lianmengtuxi.json）
- 2026-12-14 [优化] 团队招募 confirmrecruit 节点新增 backtohomepage 返回分支，并增加 post_wait_freezes 1000（涉及：resource/base/pipeline/task/teamrecruit.json）

- 2026-12-13 [调查] 用户注销并用账户密码重新登录后子会话仍以 RDP 516 断开；只读系统检查确认 Windows 10 Home China、无 3389 RDP 监听，结合微软宿主版本要求定位为家庭版 RDP 宿主条件不满足，不再建议反复注销，未修改系统设置或安装绕过工具（涉及：C:\other\MaaNikke_MXU_simulation/reports、README.md、DEVLOG.md）
- 2026-12-13 [优化] MXU 仿真外壳升级至 2.13.0-beta.3 并配置 Win32ChildSession，esc 改用绑定控制器、自动入口不再操作主会话游戏；同步两份活动 Pipeline 和模板图，新增子会话隔离及配置保留测试。真实子会话在 Windows RDP 自动登录阶段断开，后台截图/输入验收仍待系统登录条件处理（涉及：C:\other\MaaNikke_MXU_simulation、DEVLOG.md）
- 2026-12-13 [优化] 将 MXU 迁移仿真整体移至同级独立目录 C:\other\MaaNikke_MXU_simulation，修正验证工具源项目定位并重定位 26 处 MPE filePath，避免 MPE 混扫或引用正式 Pipeline；保持仿真业务快照及正式业务文件不变（涉及：C:\other\MaaNikke_MXU_simulation、DEVLOG.md）
- 2026-12-10 [调查] 核验正式/仿真 Agent 协议 8/9 与原生库版本，同版本握手、16/6 注册及自定义动作/识别实测通过，双向混连按预期拒绝；另发现仿真 esc 真实框架 DLL 路径缺口，单独记录待迁移前处理（涉及：mxu_migration_simulation/reports/agent-protocol-validation.json、DEVLOG.md）
- 2026-12-10 [优化] MXU 仿真迁至项目根独立忽略目录，增加写入前预检、当前启动日志、运行时注册数、Agent 声明及引用闭包验证，修复独立审查发现的假通过盲点（涉及：mxu_migration_simulation/、DEVLOG.md）
- 2026-12-10 [优化] 更新项目内 Everything-Maa 至 0.2.0（13 个 Skill 及 MCP），并在本地仿真中按 MAAEND 风格拆分 tasks/import 与共享 resource，保持任务、节点、图片及 Custom 业务语义不变，完成全量验证（涉及：.kimi-code/、mxu_migration_simulation/、docs/superpowers/、DEVLOG.md）
- 2026-12-10 [新增] 新建本地忽略的 MXU 迁移仿真，完成资源引用精简及 MaaFramework 6.1 Beta、Agent 协议 9、maa-tools 与解压版 MXU 启动验证（涉及：mxu_migration_simulation/、DEVLOG.md）

---

## v3.0.2 - 2026-12-09

- 2026-12-09 [优化] CoinsInRush 更新 Story 2 进入与重复关卡模板图，入口模板由 Hard 改为 Story 2；快速战斗增加关卡信息确认节点并调整等待（涉及：resource/base/pipeline/task/limitedevent/CoinsInRush.json、resource/base/image/limitedevent/CoinsInRush/CoinsInRush_story2_into.png、resource/base/image/limitedevent/CoinsInRush/CoinsInRush_story2_repeat.png）
- 2026-12-09 [优化] 咨询送礼完成状态补充「最高等级」「彼此的」OCR 识别，送礼后 post_wait_freezes 由 500 调整为 0（涉及：resource/base/pipeline/task/inquiryandgift.json）

---

## v3.0.1 - 2026-12-07

- 2026-12-07 [优化] interface 任务名由「联盟突袭beta」改为「联盟突袭」（涉及：interface.json）
- 2026-12-07 [优化] 联盟突袭调整挑战与队伍切换流程，补充剩余次数、活动结束/未开放及战斗状态识别，更新 Boss 选择与奖励领取分支（涉及：resource/base/pipeline/task/lianmengtuxi.json）
- 2026-12-07 [优化] CoinsInRush 与 GoddessFall 快速战斗点击后增加 post_wait_freezes 1000（涉及：resource/base/pipeline/task/limitedevent/CoinsInRush.json、resource/base/pipeline/task/limitedevent/GoddessFall.json）
- 2026-12-07 [优化] 招募结果返回主页节点增加左上角 OCR 识别范围（涉及：resource/base/pipeline/task/backtohomepage.json）

---

## v3.0.0 - 2026-12-02

- 2026-12-02 [优化] 竞技场退出增加 back2 返回模板；finishfight 等待冻结由 300000 调整为 2000、timeout 由 20000 调整为 300000，intoarenafight timeout 由 60000 调整为 300000（涉及：resource/base/pipeline/task/arena.json）
- 2026-12-02 [优化] 咨询送礼扩大 checksendgift 与 highestaffinity 的 OCR ROI，调整 choosegift 模板顺序，gift 增加 post_wait_freezes 500（涉及：resource/base/pipeline/task/inquiryandgift.json）
- 2026-12-02 [优化] 登录活动奖励领取链新增 loginrewards_claimrewards_juese 角色确认节点（涉及：resource/base/pipeline/task/loginrewards.json）
- 2026-12-02 [优化] 前哨基地防御调整免费/钻石歼灭分支顺序、退出兜底与 spenddiamondstocleaning_return 重试上限（涉及：resource/base/pipeline/task/outpostdefense.json）
- 2026-12-02 [优化] 启动游戏新增 stargame_checkinhomepage 主页组合识别分支，startgame_back 模板匹配 threshold 设为 0.75（涉及：resource/base/pipeline/task/startgame.json）
- 2026-12-02 [优化] 协同作战退出增加 timeout 120000，模式选择与匹配节点增加 checkteambattle 异常回退（涉及：resource/base/pipeline/task/teambattle.json）
- 2026-12-02 [优化] 每日免费招募扩大 OCR ROI，dailyfreecruit 的 max_hit 由 2 调整为 4（涉及：resource/base/pipeline/task/teamrecruit.json）
- 2026-12-02 [优化] GoddessFall 更新 hard 入口与 story2 无权限模板，story2 重复关卡模板改用 repeat 命名，角色确认节点补充点击动作，移除重复 hard 入口模板引用（涉及：resource/base/pipeline/task/limitedevent/GoddessFall.json、resource/base/image/limitedevent/GoddessFall/）
- 2026-12-02 [优化] CoinsInRush 的 2 张模板图文件名由 replace 更名为 repeat，并同步 CoinsInRush_into11_pic 的 template 引用，图片与路径一一对应（涉及：resource/base/image/limitedevent/CoinsInRush/、resource/base/pipeline/task/limitedevent/CoinsInRush.json）
- 2026-12-02 [新增] 由 GoddessFall.json 派生 CoinsInRush.json：全量替换 268 处（含 claim 粘连节点名 9 处），同步 anchor/MPE/便签与模板路径，复制模板图 10 张，interface 同时保留 GoddessFall 与 CoinsInRush 限时活动注册，verify_pipeline 双文件验收全绿（83 节点、锚点 refs 一致）（涉及：resource/base/pipeline/task/limitedevent/CoinsInRush.json、resource/base/image/limitedevent/CoinsInRush/、interface.json）
- 2026-11-29 [文档] 历史打包模板由 v2.x.x 更名为 v3.x.x，发版 skill 明确 v3.0.0 起所有 3.x 及后续版本必须内置完整 Python Agent；v2.4.2 目录与 GitHub Release ZIP 的 516 个文件逐项一致，无需还原（涉及：.kimi-code/skills/maanikke-release/SKILL.md、F:\MaaNikke历史版本备份）
- 2026-11-28 [优化] 历史打包模板与 C:\other\MaaNikke 同步注入完整 Python 和 MaaFramework 5.14.3 / 协议 8 组件，三件套逐项一致，发行目录 MFAA 实际握手成功；MPE 资源错误定位为自动扫描带入重复子路径、仅含 OCR 的旧目录和历史归档，两种模式显式保留 resource/base 并复检均为 0 错误、0 警告（涉及：MPEsimple.txt、历史打包模板、C:\other\MaaNikke）
- 2026-11-28 [修复] 完善协议 8 安装与发版异常路径：目录安装兼容 Windows 跨父目录移动失败，MFAA 备份与替换分阶段且回滚逐项容错；发版启用 fail-fast，新增三件套/框架/Python 事务同步与真实干跑，外部 pip 安装校验兼容 v 前缀（涉及：tools/mfaruntime/、tools/pyruntime/、agent/main.py、.kimi-code/skills/maanikke-release/SKILL.md、docs/dev/embedded-python-plan.md）
- 2026-11-28 [优化] Agent 与 MFAA 原生框架统一升级至 MaaFramework 5.14.3 / 协议 8，内置 maafw 与外部回滚基线同步更新；新增官方 MFAA 2.16.6 组件锁定更新、备份回滚和发版接线，MFAA 与 MPE 5.16.1 均通过真实握手及 custom 验收（涉及：tools/pyruntime/、tools/mfaruntime/、python/、agent/main.py、runtimes/win-x64/native、libs/、.kimi-code/skills/maanikke-release/SKILL.md、MPEsimple.txt、docs/）
- 2026-11-28 [优化] 完成内置运行时离线验收：真实 Agent 握手 16 action/6 recognition、正式 Pipeline custom 映射、CheckDate 与 RotatedOCR 真实任务、中文空格路径、损坏失败态、esc DLL 回退及逐文件哈希离线重建均通过；独立审查后补充 MAAFW_BINARY_PATH 隔离、协议/全依赖严格校验和验收解释器身份断言（涉及：tools/pyruntime/、agent/main.py、agent/agent_runtime.py、docs/dev/embedded-python-plan.md）

- 2026-11-28 [新增] v3.0.0 内置 Agent Python 运行时：新增带 SHA256 的依赖锁文件与构建脚本，生成隔离的 Python 3.14.7 + maafw 5.12.2 + numpy/Pillow/StrEnum + 3 个 Agent 原生 DLL；interface 改用 python/python.exe，内置模式严格校验清单且不联网安装，外部 Python 回滚仅接受协议 7 并保留显式安装开关（涉及：tools/pyruntime/、python/、agent/main.py、agent/agent_runtime.py、interface.json、.gitignore）
- 2026-11-28 [文档] 明确 v3.0.0 及之后版本必须重新下载完整安装包，不再支持三件套升级；发版流程注入并同步完整 python/，同步依赖安装说明、启动链路、esc 原生库回退与内置运行时开发规范（涉及：README.md、DEVELOPMENT.md、AGENTS.md、DEVLOG.md、DependencySetup_依赖库安装_win.bat、.kimi-code/skills/maanikke-release/SKILL.md、agent/custom/）

- 2026-11-27 [文档] 新增 Agent 运行时内置改动计划（docs/dev/embedded-python-plan.md）：便携 Python 3.14.7 + 精简依赖（maa 纯 py + 3 个原生 DLL + numpy + Pillow + strenum）全内置，实测包 121.8→≈156 MB、首启零联网，含构建脚本规格、4 个文件的代码改动、发版流程插入点、7 项验证清单与回滚路径；附录记录必须带/可不带的依赖清单、最小原生 DLL 集与 MFAA 侧 child_exec 源码依据（涉及：docs/dev/embedded-python-plan.md）

- 2026-11-22 [修复] Agent 启动统一 stdout/stderr 为 UTF-8，正常就绪提示不再写入 stderr，避免 MPE 卡片中文乱码（涉及：agent/main.py、agent/agent_runtime.py、DEVELOPMENT.md）
- 2026-11-22 [优化] limitedevent 商店总入口 limitedeventshop_claim 改用 NodeChecklist 顺序扫描五个道具，next 移除 return/return2 旧回扫分支引用，保留原有点击购买链与确认后锚点返回（涉及：resource/base/pipeline/task/example/limitedevent.json、DEVELOPMENT.md）
- 2026-11-22 [新增] 新增 NodeChecklist custom action：按 nodes 顺序完整继承原节点识别，默认每项识别 5 次、间隔 500ms；初始禁用项直接跳过，未命中项在本次任务内禁用并在重入时跳过，命中交还原生 next，全部结束进入 finish；附离线单元测试（涉及：agent/custom/action/my_actions.py、tools/nodechecklist_test/test_nodechecklist_units.py、DEVELOPMENT.md、docs/superpowers/plans/2026-11-22-nodechecklist.md）

---

## v2.4.2 - 2026-11-18

- 2026-11-18 [优化] 单人突击新增 soloraid_event_end 节点（识别活动结束图回主页）与 soloraid_finish_comfirm 结算确认兜底分支，新增模板图 soloraid_event_end.png（涉及：resource/base/pipeline/task/soloraid.json、resource/base/image/soloraid/soloraid_event_end.png）
- 2026-11-18 [优化] 协同作战匹配节点 next 顺序调整（teambattlepre 优先于 teambattlematch），teambattleaccept_fail 增加 post_wait_freezes 1000（涉及：resource/base/pipeline/task/teambattle.json）
- 2026-11-18 [优化] 每日商店免费领取确认节点 next 增加 confirm0zuanpay 兜底分支（涉及：resource/base/pipeline/task/freeshopdaily.json）
- 2026-11-18 [优化] 爬塔战斗节点 timeout 8000→300000，无限之塔入口 OCR/模板识别 ROI 调整（涉及：resource/base/pipeline/task/climbtower.json）
- 2026-11-18 [优化] 竞技场入口「竞技场」OCR 与 intoarena 模板识别 ROI 调整（涉及：resource/base/pipeline/task/arena.json）
- 2026-11-18 [优化] 模拟室节点识别 ROI 微调（涉及：resource/base/pipeline/task/simroom.json）
- 2026-11-18 [优化] LiecauseRecoil 活动关卡进入与奖励领取节点调整：story2 进入模板替换、新增 stagematch 关卡号识别进入节点、claimrewards 补角色确认弹窗分支、点击偏移与 ROI 调整（涉及：resource/base/pipeline/task/limitedevent/LiecauseRecoil.json、resource/base/image/limitedevent/LiecauseRecoil/）
- 2026-11-18 [优化] startnikke.ahk 新增 #SingleInstance Ignore（脚本已运行时静默忽略重复启动）（涉及：startnikke.ahk）
- 2026-11-18 [优化] interface.json 移除「限时活动(newflavor)」注册，限时活动只保留「限时活动(GoddessFall)」（活动结束）（涉及：interface.json）
- 2026-11-18 [新增] 由 LiecauseRecoil.json 派生 GoddessFall.json：全量改名 265 处（rename_task.py 256 处 + claim 粘连节点名单独替换 9 处），复制模板图 9 张，interface.json 注册切换为「限时活动(GoddessFall)」，verify_pipeline 双文件对比全绿（82 节点、锚点 refs 一一对应）（涉及：resource/base/pipeline/task/limitedevent/GoddessFall.json、resource/base/image/limitedevent/GoddessFall/、interface.json）
- 2026-10-24 [优化] 整理资源包：将未被 Interface 任务/option 及保留 Pipeline 引用的 10 个历史/示例 JSON 与 82 张未引用图片归档至 temp/resource_archive_20261024_103328（保留原相对路径及 SHA-256 清单），保留 28 个 JSON、108 张图片；引用/模板/Custom 映射、图片解码与 MaaFramework 5.12.2 资源加载校验通过，并补齐临时校验器的 repeat_wait_freezes 官方字段白名单（涉及：resource/base/pipeline/、resource/base/image/、temp/verify_pipeline.py）

---

## v2.4.1 - 2026-10-21

- 2026-10-21 [优化] newflavor 限时活动适配 hard 难度关卡：canintoevent 模板补 newflavor_hard_into.png、repeat 模板补 newflavor_hard_repeat.png，hard 进入/重复/无权限 3 张模板图更新（涉及：resource/base/pipeline/task/limitedevent/newflavor.json、resource/base/image/limitedevent/newflavor/）
- 2026-10-21 [优化] stagematch 关卡号匹配范围由 1-10/1-11 扩展至 1-1~1-11（涉及：agent/custom/reco/stagenum.py）
- 2026-10-21 [新增] 由 UnbreakableSphere.json 派生 LiecauseRecoil.json：全量改名 258 处（rename_task.py 249 处 + claim 粘连节点名单独替换 9 处），复制模板图 13 张，interface.json 注册切换为「限时活动(LiecauseRecoil)」，verify_pipeline 双文件对比全绿（涉及：resource/base/pipeline/task/limitedevent/LiecauseRecoil.json、resource/base/image/limitedevent/LiecauseRecoil/、interface.json）
- 2026-10-17 [调查] 用户报"更新 2.4.0 后弹缺 VC++ 运行库、回退 2.3.9 正常"：两版 zip 全部 175 个 exe/dll 逐字节相同（仅三件套差异），弹窗是 MFAAvalonia 启动时 Maa 原生库加载异常的兜底猜测（App.axaml.cs `DiagnoseWindowsStartupDependencyIssue`），非真实 VC++ 检测；用户侧 0x80070666 证明运行库已装。根因在覆盖更新过程（文件占用/杀软拦截/MOTW），建议全新目录解压

---

## v2.4.0 - 2026-10-16

- 2026-10-16 [优化] 竞技场 finishfight 节点 pre_wait_freezes 500→300000、新增 timeout 20000（战斗结算等待画面冻结延长至 5 分钟）（涉及：resource/base/pipeline/task/arena.json）

- 2026-10-16 [优化] 爬塔 climbtower_intofight_Node 节点 timeout 60000→300000（进入战斗等待超时延长，缓解战斗结束直接连战导致的识别空转超时）（涉及：resource/base/pipeline/task/climbtower.json）

- 2026-10-16 [优化] 咨询妮姬 nikke1/2/3 点击节点 next 增加自我引用重试分支（涉及：resource/base/pipeline/task/inquiryandgift.json）

- 2026-10-16 [优化] 团队招募 recruitswiepResetCount 节点新增 timeout 120000（涉及：resource/base/pipeline/task/teamrecruit.json）

- 2026-10-16 [优化] UnbreakableSphere 限时活动节点整理：into11_error_pic→into11_pic、canintoevent_error→canintoevent、end→endshop、checkintoeventreturn→exchange 改名；SKIP expected 补"跳过"；多处 ROI 调整为 [0,0,90,200]；新增 threshold 0.85；stagestart timeout 60000→180000；into11_pic 新增 timeout 180000（涉及：resource/base/pipeline/task/limitedevent/UnbreakableSphere.json）

- 2026-10-16 [优化] maanikke-release skill 第一步新增"DEVLOG 未发布区从 git 记录补全"：发版时对上个 release commit 做 diff（含未提交改动），对照已有条目去重后按 diff 推断补写缺失留痕，再参与 changelog 过滤合并（涉及：.kimi-code/skills/maanikke-release/SKILL.md）

- 2026-10-16 [文档] MPEsimple.txt 重写至 v2.1.0 现实：自管理依赖改在 %LOCALAPPDATA%\mpelb\runtime（项目根 runtime/maafw 已不被读取）；新增 agent 链路小节（卡片"启动程序"指向 .venv-mpe、maafw 须与 mpelb 钉版 mfwVersion 精确同版、升级后同步命令）（涉及：MPEsimple.txt）

- 2026-10-16 [修复] .venv-mpe 的 maafw 5.14.0 → 5.14.3，与 mpelb v2.1.0 自带 MaaFW（钉版 mfwVersion=5.14.3）精确对齐：卡片"启动程序"已在 .venv-mpe 时 maafw 层握手成功（start_up=True、打印"Agent 就绪"），但 mpelb 随后断开连接报"agent client connect failed"——历史上 MPE 链可用期均为两侧精确同版，跨 minor（5.14.0↔5.14.3）不被接受；stderr 乱码为卡片编码显示问题（内容是"等待任务调度"正常消息），非异常；已经用户实测恢复；GUI 链不受影响（涉及：.venv-mpe（gitignored）；agent_runtime.py:55-56 佐证）

- 2026-10-16 [调查] MPE 拉起 agent 失败（前端 agent 卡片报"Agent 握手失败: agent client connect fail"）根因：mpelb 自升 v2.1.0（10-13）后自带 MaaFW 为 v5.14.3（协议 8，装在 %LOCALAPPDATA%\mpelb\runtime，不再用项目 runtime/maafw），而 agent 子进程走系统默认 python（maafw 5.12.2，协议 7）——9-27 系统 maafw 降回 5.12.2 修 GUI 链后 MPE 链即断；修法：MPE agent 卡片"启动程序"指回 .venv-mpe/Scripts/python.exe（maafw 5.14.0，协议 8）；GUI 链不受影响（项目文件未改动）

- 2026-10-16 [优化] interface.json 移除 wisdomspring 注册（活动已结束）；pipeline 文件与模板图目录保留作派生源（涉及：interface.json）

- 2026-10-16 [新增] interface.json 加回 wisdomspring 限时活动注册块（涉及：interface.json）

- 2026-10-16 [新增] 自 wisdomspring.json 派生新限时活动任务 newflavor.json（216 处替换，含 anchor/MPE/便签），模板图目录复制为 image/limitedevent/newflavor/（10 张），interface.json 新增 newflavor 注册（涉及：resource/base/pipeline/task/limitedevent/newflavor.json、resource/base/image/limitedevent/newflavor/、interface.json）

---

## v2.3.9 - 2026-10-13

- 2026-10-13 [新增] UnbreakableSphere 适配 hard 部分关卡（涉及：resource/base/pipeline/task/limitedevent/UnbreakableSphere.json、resource/base/image/limitedevent/UnbreakableSphere/）

- 2026-10-13 [优化] 模拟室 5C 关卡识别范围与阈值调整（涉及：resource/base/pipeline/task/simroom.json）

- 2026-10-10 [调查] UnbreakableSphere（限时活动）清完 STORY 末关后死循环 50 分钟根因查明（用户提供的 release 版 `C:\other\MaaNikke` 日志，task_id=200000022）：04:59:52 启动 → 05:00:31 起连打两个**首次通关**关卡（`_noquickfight` 命中"在首次通关该关卡后，即可进行快速战斗。"，两场真实战斗 05:00:49/05:01:39）→ 05:01:57 结算页（"1-12 故事"）无"下一关卡"按钮，`_no_nextstage` 命中 → `_finish` 点击结算页 → 游戏播剧情回到 **"活动地区"世界地图页**，而 `_finish` 的 next 链（`cjeckeventpage` 只认"活动关卡"、`jumpstory` 认右上角 X、`newspace` 认"前往区域"、`finish_click` 为 DirectHit）无任何分支识别该页 → 死循环。循环实况（05:02:00–05:52:33）：共点击 3633 次 = `finish_click` 2123（固定点 1029,297 空点）+ `jumpstory` 1509（OCR 把右上角**邮件+九宫格菜单图标**读成 "X"/"XO"，0.86–0.96，反复点 ≈1260,20，把 SUB MENU 弹窗点开又点掉，05:09 起弹窗反复出现），`_finish` 进入 3636 次，最终由用户 05:52:33 手动停止（任务耗时 3161.9s）。机制层根因：① `_finish` 的 next 列表无次数闸门，`[JumpBack]finish_click` 是 DirectHit（恒定命中）+ JumpBack 回跳后框架**只重跑 next 列表、不重跑 `_finish` 自身识别**（实证：PipelineNode.Starting 3636 次 vs Recognition.Starting 仅 2 次），节点永不失败 ⇒ 画面不变即无限循环；② 退出唯一出口 `cjeckeventpage` 认"活动关卡"（关卡列表页），而本次落到"活动地区"页的**具体路径**是：清掉章末关（结算页显示"1-12 故事"且**无「下一关卡」按钮**——对照 1-11 结算页有该按钮且票数 4/5，非缺票所致）→ 章节收尾剧情（05:02:01 `jumpstory` 命中"跳过"并点掉）→ 游戏弹 **"FIELD CHANGED"区域切换页**（按钮「前往区域」，注明"不消耗入场券"）→ pipeline 自身的 `newspace` 节点命中"前往区域"（05:02:04.258，score 1.0，box [607,416,50,13]）点击 (618,424) → LOADING → **活动地区**。`newspace` 与整条 `_finish` 链**自 v2.3.6 起未变**，属长期潜伏缺陷，本次是首次走到章末（此前 10-09 等日票券耗尽卡在中段关，`newspace` 历史命中 0 次）；③ 10-09 同位置卡 ~28s 是因为当天"下一关卡"被拒（`_nochance1` 命中"…道具不足。"）游戏留在关卡列表页、中段关剧情结束回"活动关卡"而自愈。修复方向：`_finish` 的 next 链补计数闸门（仿既有 `_nextstage_return` max_hit=5 / `_eventstage_return_last` max_hit=2 / `_12_no_end_return` max_hit=2）；`finish_click` 加识别条件或 max_hit，避免"DirectHit 兜底 + JumpBack"必死组合；**补一条认"活动地区"的分支**（`newspace` 点完「前往区域」后/或 `_finish` 的 next 里识别"活动地区"，点 STORY/挑战 回关卡列表，或直接 JumpBack 到 `claimrewards`/`_end` 收尾——这是章末收尾的正解去向）；`jumpstory` 的 ROI [1150,0,128,120] 与 expected "X" 需收紧/锚定，避免误读右上角图标（该 ROI 原为剧情页「记录跳过」文字按钮设计，命中框 [1150,9,104,19] s=0.9997；活动地区页同 ROI 里是邮件+九宫格菜单图标+红点，被 OCR 读成 "X"/"XO"/"文X"（1176/332/1 次，s=0.55–0.96）；**注意单纯提高 threshold 无效**——误读最高 0.96 高于任何常用阈值，且该节点未写 threshold 走默认 0.3，需改特征：删单字符 expected + 同帧锚定"跳过/TAB 提示"或改 TemplateMatch 跳过按钮）（涉及：resource/base/pipeline/task/limitedevent/UnbreakableSphere.json）

---

## v2.3.8 - 2026-10-09

- 2026-10-09 [新增] UnbreakableSphere 适配 story2 部分关卡（涉及：resource/base/pipeline/task/limitedevent/UnbreakableSphere.json、resource/base/image/limitedevent/UnbreakableSphere/）

- 2026-10-09 [优化] interface 移除已结束的 wisdomspring 限时活动任务（涉及：interface.json）

- 2026-10-06 [调查] 爬塔（企业塔）流程反复失败根因查明（用户提供的 D:\MaaNikke_win_v2.0.0_beta1 日志，10-03 起每 1-2 天一次，最新 10-06 10:59）：战斗结束后 confirmfightend 连续 6 次命中并点击「点击任意处进行下一步」过结算页，但游戏未返回塔页面而是直接进入下一场战斗（疑似胜利页「自动挑战」处于勾选状态，pipeline 无任何节点操作该开关）；confirmfightend 的 next 列表没有战斗中兜底分支且 timeout 仅 8s，识别空转超时 → climbtower 任务失败。当前 dev 版该节点设计与 beta1 完全相同，缺陷仍存在。修复方向：用户侧在塔页面取消勾选「自动挑战」；或 pipeline 侧给 confirmfightend 的 next 末尾加战斗中分支（参照 confirmfightendoage → confirmfightend_inverse → [Anchor]climbtower_intofight_anchor 的既有模式，或 JumpBack 到战斗等待节点 climbtower_intofight_Node）（涉及：resource/base/pipeline/task/climbtower.json）

- 2026-10-04 [优化] 将 create-maa-project 与 maa-mcp 两个 MCP 服务器从全局 `~/.kimi-code/mcp.json` 迁移至项目级 `.kimi-code/mcp.json`，仅在本项目会话中加载，其他项目不再加载（全局侧已备份并移除，playwright 保留全局）；`.kimi-code/mcp.json` 加入 `.gitignore` 不提交（涉及：.kimi-code/mcp.json、.gitignore）

---

## v2.3.7 - 2026-10-03

- 2026-10-03 [优化] 协同作战默认选择普通模式（涉及：resource/base/pipeline/task/teambattle.json）

- 2026-10-03 [优化] 领取派遣公告栏奖励时冒出的菲比商店弹窗的关闭处理（涉及：resource/base/pipeline/task/dispatchboard.json）

---

## v2.3.6 - 2026-10-02

- 2026-10-02 [文档] maanikke-release skill 第六步定案变更：不再用 Computer Use 操作 QQ 发送，改为 changelog 纯文本复制到系统剪贴板 + 告知 zip 路径，由用户自行粘贴/拖拽发送（涉及：.kimi-code/skills/maanikke-release/SKILL.md）

- 2026-10-01 [文档] maanikke-release skill 第六步补充坑点：严禁脚本 ShowWindow 强拉托盘隐藏的 NTQQ 主窗口（假死窗：截图字节级不变、不处理任何输入，minimize/restore 无效）；QQ 运行时勿重复 launch（会开第二实例扫码登录窗）；正确恢复路径=用户点托盘图标或重启 QQ（涉及：.kimi-code/skills/maanikke-release/SKILL.md）

---

## v2.3.5 - 2026-10-01

- 2026-10-01 [修复] esc 触发时会把当前最大化的前台窗口"向下还原"（取消最大化）：`_force_foreground()` 恢复原前台窗口时无条件 `ShowWindow(SW_RESTORE)`，而 SW_RESTORE 对最大化窗口的官方语义即还原为原始大小，等同手动点"向下还原"；该行本意仅处理原窗口最小化的边角。修复：加 `IsIconic` 守卫，仅窗口最小化时才 SW_RESTORE，最大化/正常窗口只 BringWindowToTop + SetForegroundWindow（不改变最大化状态）（涉及：agent/custom/action/my_actions.py）

- 2026-10-01 [修复] esc action 在真实 agent 进程内必然失败，根因查明并修复：AgentServer 模式下 maafw 绑定的 `Library.framework()` 被路由到 MaaAgentServer stub 库，`MaaWin32ControllerCreate` 等控制器 API 未实现（原生报 "MaaAgentServer Not implement this API"），原实现创建 Win32Controller 即抛 RuntimeError——当日实跑未暴露是因为 clickclaim 全程未命中、节点从未执行（92 次探测全 Failed）。修复：ctypes 独立 WinDLL 加载真正的 MaaFramework.dll（优先 pip maafw 自带 `maa/bin/`，回退 `runtimes/win-x64/native/`）直调 C API（Create→PostConnection→Wait→PostClickKey(27)→Wait→Destroy），签名镜像自 `maa/controller.py`，与绑定的 stub 库互不干扰；已实测 action 本体直调成功，游戏画面正确后退一屏（无限之塔主界面→塔选择界面）（涉及：agent/custom/action/my_actions.py、DEVELOPMENT.md、AGENTS.md）

- 2026-10-01 [新增] esc custom action（无参数）：复用 MAA Seize 通道发真实 ESC——FindWindow 定位游戏窗口，临时创建 keyboard_method=Seize 的 Win32Controller 发 click_key(27)（框架自动强拉前台、发送带扫描码真实按键），发键后 AttachThreadInput 挂载法切回原前台窗口；游戏瞬时前台即发即回，pipeline 后台配置不变（涉及：agent/custom/action/my_actions.py、DEVELOPMENT.md）

- 2026-10-01 [调查] 新增后台 ESC 消息欺骗实测脚本：WM_ACTIVATE/WM_SETFOCUS 伪造、AttachThreadInput 挂接 + PostMessage 三变体，附 PostMessage 阴性对照与前台 SendInput 阳性对照，纯 ctypes 无 maafw 依赖（接 9-30 键盘失效调查，已完结：4 个后台欺骗变体全无效，与 9-30 结论一致；对照 MaaFramework SeizeInput.cpp 源码给手写 SendInput 补齐扫描码（MapVirtualKeyW）、50ms 按下时长、TOPMOST 抖动后仍无效；MAA Seize 通道实测有效——截图证实大厅 ESC 呼出"结束游戏"确认框，esc action 据此实现）（涉及：temp/test_bg_esc_spoof.py、temp/test_seize_today.py）

- 2026-09-30 [调查] ClickKey 27（ESC）失效根因查明（经用户指正与两轮实测修正）：**游戏客户端更新后不再处理消息注入的键盘输入（SendMessage/PostMessage 全家），前台后台均无效；仅真实输入（Seize/SendInput）且游戏前台时有效；鼠标注入点击不受影响**。证据链：① 9-29 凌晨 release 4 次 ESC（SendMessageA）全部生效，vision 截图证实页面切换（clicktoback 关 DAILY LOGIN 弹窗 04:39:48、exitfightarena×2 退 ROOKIE/SPECIAL ARENA、exittower 退无限之塔）；② 9-30 晚 dev 同 pipeline 的 exitfightarena/exittower×2 全部无效（页面不动，靠 checkarena_return/closeclimbingtower/backtohomepage 点击兜底恢复），wisdomspring_end 无兜底连按 79 次死循环；③ 对照实测（temp/test_esc_methods.py）：在 ESC 绑定已验证的页面、GetForegroundWindow 确认游戏前台的前提下，SendMessageWithCursorPos(32，项目配置)/SendMessage(2)/PostMessage(4) 全部无效，Seize(1) 有效；BackgroundManagedKeys（option 7，连接前设置）后台实测亦无效（temp/test_managed_keys2.py）；同日 21:35 日常全流程靠 PostMessage 点击正常跑完，仅键盘失效。配置与框架版本自 2026-05-10（d23071d）起未变，排除 MAA 侧回归；变化发生在 9-29 凌晨→9-30 晚之间，与新活动 wisdomspring 上线同步，指向游戏客户端补丁改了键盘输入处理（疑似改走 Raw Input/前台焦点轮询，注入消息不再产生按键事件）。修复方向：ESC 节点改点击各页「返回」按钮（与输入方式无关，最稳）；或 keyboard 换 Seize（仅前台有效且抢焦点）；Interception(512) 可后台真实输入但需装驱动（涉及：全部含 ClickKey 27 节点的 pipeline 文件）

- 2026-09-30 [优化] UnbreakableSphere MPE 画布布局重排：60 个共有节点坐标对齐 wisdomspring，12 个独有节点（入口链/签到/挑战确认）安置到邻近空位；锚点/外部引用标记同步 ws 位置；分组框修复（兜底→canintoevent_error、新增 event11/分组/需适配enter点位，删除引用已删节点的 2 个失效分组）（涉及：resource/base/pipeline/task/limitedevent/UnbreakableSphere.json）

- 2026-09-30 [优化] UnbreakableSphere 流程重构对齐 wisdomspring 架构：关卡选择改用 `swipestage_re` + Or(OCR+Pic) 识别 12 关状态；简化进入关卡链路（删除冗余跳转和重试节点，改为 `canintoevent_error` 直进）；统一各种 `repeat`、`wait_freezes` 和超时参数（涉及：resource/base/pipeline/task/limitedevent/UnbreakableSphere.json、resource/base/image/limitedevent/UnbreakableSphere/）

- 2026-09-30 [优化] interface.json 移除「限时活动(absolute)」注册（release 副本 C:\other\MaaNikke 同步移除；absolute.json 与模板图目录保留作派生源，与 p5.json 同例）（涉及：interface.json）

- 2026-09-30 [新增] 派生限时活动 UnbreakableSphere.json（自 p5.json，101 节点；含 claimp5_* 签到子流程一并改名 claimUnbreakableSphere_* 避免与 p5.json 节点键冲突；复制 4 张模板图；interface.json 新增「限时活动(UnbreakableSphere)」注册，沿用「选择需要兑换的道具」option）（涉及：resource/base/pipeline/task/limitedevent/UnbreakableSphere.json、resource/base/image/limitedevent/UnbreakableSphere/、interface.json）

- 2026-09-27 [新增] maanikke-release skill 新增第六步「QQ 群全自动发送」：发版完成后默认向 MaaNikke 群发送 changelog 文本与 zip 文件；kimi-cu-win「截图+坐标」操作 NTQQ（UIA 树为空），文本/文件均走「PowerShell 设剪贴板 → click 输入框 → Ctrl+V」分步法（一体化 type_text 实测丢粘贴），发送走按钮坐标点击，逐步截图自检、异常即停；QQ 未运行时启动（用户已设自动登录）；本步失败不影响发版主流程（涉及：.kimi-code/skills/maanikke-release/SKILL.md）

---

## v2.3.4 - 2026-09-27

- 2026-09-27 [文档] 版本基线刷新：MFAA v2.13.0 / MaaFramework 原生 v5.12.2 / maafw==5.12.2；全局 maafw 从 5.14.0 降回 5.12.2 修复 agent 协议不匹配（5.13+ 协议 8 vs 主进程协议 7）导致的启动失败；main.py 锁定版本常量与警告文案同步更新（放行逻辑不变）（涉及：AGENTS.md、DEVELOPMENT.md、agent/main.py）

---

## v2.3.3 - 2026-09-26

- 2026-09-26 [优化] pipeline-task-rename skill 纳入 interface.json 联动：rename_task.py 新增 `--update-interface`（定点切换 entry + name 的 `(旧名)` 后缀，写盘前断言 entry 唯一、旧 entry 0 残留、option 引用已定义、JSON 合法，任一不满足拒改）；SKILL.md 覆盖清单扩为 9 项、验收新增 interface 合规复核；temp 合成场景正/负向路径实测通过（涉及：.kimi-code/skills/pipeline-task-rename/rename_task.py、SKILL.md）
- 2026-09-26 [优化] interface.json 限时活动入口由 colorless 切换为 wisdomspring（name/entry 同步改，option 不变）；JSON 合法、option 引用存在、pipeline 入口节点已确认（涉及：interface.json）
- 2026-09-26 [修复] agent 版本守卫误判 maafw 5.14.0"不在兼容范围"并自动降级 5.10.2：5.14.0 起 PyPI 元数据版本号带 "v" 前缀（`version('maafw')` 返回 "v5.14.0"），`_check_installed_version` 的 `int("v5")` 解析失败按不兼容处理；修复为解析前 `lstrip("vV")` 归一化，并按 5.13 协议变更的实测结论更新验收策略注释（5.10~5.12 跨 minor 实证可握手，5.13+ 接受但附"与 GUI 原生 5.10.2 握手预计失败"警告），8 组版本用例验证通过（涉及：agent/main.py）
- 2026-09-26 [调查] 系统 Python 环境 maafw 由 5.12.3 升至 5.14.0（pip 直接覆盖安装成功，agent 相关 import 冒烟通过）：目标是让 mpelb 链路与 GUI 链路共用默认 `python` 环境、消除 agent 卡片"启动程序覆盖"；mpelb 侧（runtime 5.14.0）版本已对齐，GUI 侧（原生 5.10.2 ↔ client 5.14.0）预期协议不匹配、待用户实测；回滚命令 `pip install maafw==5.12.3`（涉及：系统 Python 环境）
- 2026-09-26 [修复] mpelb 升级 v2.0.1 后桌面版 MPE（协议 1.6.0）被拒连、后端自动退出，agent 卡片报"agent client connect failed"：根因为前后端协议不匹配（前端 1.6.0 vs 后端 2.0.1），需升级桌面版至 v2.0.1；v2.0.1 钉版 mfwVersion=5.14.0，但 GitHub 下载源当前不可用（curl SSL 失败 / gh 15 分钟未完成 / deps reinstall 10 分钟仅 5MB 且安装记录校验失败回滚），改用本地 .venv-mpe 的 maafw 5.14.0 wheel 手工构建 runtime/maafw（bin + share/MaaAgentBinary + .version），启动验证全绿；.venv-mpe 的 maafw 同步升至 5.14.0 保持 agent 协议对齐。备注：手工构建的 runtime 无 mpelb v2 安装记录，网络恢复后可删 runtime/maafw 再跑 `mpelb deps reinstall mfw` 重建正规记录（涉及：runtime/maafw、.venv-mpe）
- 2026-09-26 [新增] 限时活动任务文件 wisdomspring.json 由 colorless.json 派生（198 处替换：节点/next/anchor/MPE 键/便签/template 路径），5 张模板图复制改名为 `image/limitedevent/wisdomspring/wisdomspring_*.png`；残留 0，verify_pipeline 全绿（68 节点，锚点 refs 与源文件一致）（涉及：resource/base/pipeline/task/limitedevent/wisdomspring.json、resource/base/image/limitedevent/wisdomspring/）

---

## v2.3.2 - 2026-09-19

---

## v2.3.1 - 2026-09-18

- 2026-09-12 [修复] mpelb 唤起 agent 失败（AgentServer `Protocol version mismatch`）：mpelb runtime 的 MaaFramework v5.13.0 与项目主 Python 环境 pip maafw 5.12.3 协议不一致；降 runtime 至 5.12.3 被 mpelb 拒绝（其自身按 5.13.0 API 链接，报 "The specified procedure could not be found"），故反向新建 `.venv-mpe`（maafw==5.13.0 + numpy + pillow）专供 mpelb 唤起 agent，MPE 前端 agent 卡片"启动程序覆盖"指向 `.venv-mpe/Scripts/python.exe`；不影响 GUI 主链路（仍用主环境 5.12.3 对接 GUI 原生 5.10.2）（涉及：.venv-mpe/（新增，已入 .gitignore）、.gitignore）
- 2026-09-12 [优化] .gitignore 显式列出 mpelb 相关本地路径（`runtime/`、`mpelb.exe`、根目录孤立 `maafw/`）：白名单机制下本已被默认忽略，显式排除防止后续误放行；git check-ignore 验证三条规则精确命中，`git status` 仅含预期改动（涉及：.gitignore）
- 2026-09-12 [修复] mpelb（MPE Local Bridge v1.10.0）启动报"自带 MaaFramework 依赖缺失"：该版本固定使用 exe 旁 `runtime/maafw`（自管理依赖），不读 config 的 `maafw.lib_dir`，旧版 MPEsimple.txt 的 `config set-lib`/`set-resource` 子命令已不存在；此前按旧说明手动放在项目根 `maafw/` 的 MaaFramework 不被识别（根目录该文件夹无任何代码引用，属孤立残留）。执行 `mpelb deps reinstall mfw` + `ocr` 装好自管理依赖（版本恰同为 v5.13.0），启动验证全绿；MPEsimple.txt 重写为 v1.10 实际用法（涉及：runtime/（新增，.gitignore 白名单机制下自动忽略）、MPEsimple.txt）

---

## v2.3.0 - 2026-09-10

- 2026-09-10 [文档] 新增 pipeline-task-rename skill：pipeline 任务文件派生改名流程、8 项覆盖清单、验收标准及可复用脚本，经子代理实操演练验证（涉及：.kimi-code/skills/pipeline-task-rename/、AGENTS.md）
- 2026-09-10 [新增] colorless 任务由 absolute 派生：全量改名 absolute→colorless（节点/anchor/[Anchor] 引用/$__mpe_* 键/模板路径，保留 coordinateMode 的 absolute-v1），并复制模板图目录（涉及：resource/base/pipeline/task/limitedevent/colorless.json、resource/base/image/limitedevent/colorless/）

---

## v2.2.9 - 2026-09-09

---

## v2.2.8 - 2026-09-06

---

## v2.2.7 - 2026-09-02

- 2026-09-02 [修复] stage-1 框内重读新增否决规则：原始文本可严格解析的框跳过重读。实机案例（22:20，task 200002682）：粘连框 `CLEAR1-2` 在 stage-0 四档正确地未中 1-12，但 stage-1 紧裁剪送 otsu 提取图重读时横杠丢失读成纯数字 `"12"`，纯数字尾段档误中 1-12（旧 agent 进程问题修复后暴露的真实第二路径）。逻辑闭环：能严格解析却没在 stage-0 命中当前 expected ⇒ 解析值 ≠ expected ⇒ 框属于别的关卡，重读只会降信息引入歧义；`HII`/`H`/`-11`/裸 `"12"` 等解析不出的框不受影响，重读兜底行为不变。新增 1 条单测（整图 CLEAR1-2 + 重读 "12" 场景：1-12 不中、1-2/1-11 严格命中保持）先红后绿，并补对称用例（CLEAR1-1 重读丢横杠成 "11"：1-11 不中、1-1 严格命中）——否决规则为通用机制，1-1/1-11 粘连框同受保护，全量单测 + E2E 全绿（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py）
- 2026-09-02 [调查] 21:56 实机 1-2 被误报成 1-12（detail: matched=1-12, ocr_text='CLEAR1-2', source=整图）根因：**MPE 长驻 agent 进程持有的修复前旧代码**——旧版锚点尾段档 `_digits` 全串拼接把 "CLEAR1-2" 拼成 "12" 误中 1-12，该 bug 已于当日修复（取 `findall` 最后一个数字组）。硬时间线：agent 进程（socket e89e40cd，PID 15852）19:46:01 启动后贯穿全部 MPE 测试（maafw.log 全程仅此一个 socket）从未重载；修复落盘 ~20:30（test_stagepre_e2e.py mtime）；误中发生于 21:56——运行的即 19:46 前旧模块。离线逐档模拟实证当前代码不可能产出此匹配（CLEAR1-2×1-12 严格/宽松/锚点尾段/单H 全 False），同场景复现正确行为：1-12 未命中、1-2 严格档命中（parse_stage 从粘连框解析出 (1,2)）。注意：AGENTS.md"重启任务即生效"仅适用 MFAA GUI（每任务新启 agent）；MPE 编辑器 agent 长驻，改完 Python 代码需重启 MPE/agent 才生效；release 目录 C:\other\MaaNikke 的 stagenum.py 仍是旧版（发版时才同步）（涉及：无代码改动）
- 2026-09-02 [调查] stagematch `return` 参数（整轮皆空后 false=立即 error/true=循环到 timeout）试装后回退：实现依赖"analyze 抛异常使节点立即 Failed"，实机验证不成立——agent 是独立子进程，异常在 ctypes 回调层被吞（打印 "Exception ignored"），主进程只收到普通"未命中"（ret=false），框架按重试循环再调 analyze，表现为"action 执行完又识别"。MaaFW 源码（PipelineTask.cpp）实证：识别未命中→每隔上个节点 rate_limit（默认 1s）重试，直到**上个节点** timeout（默认 20000）耗尽→判负→走**上个节点**的 on_error；custom reco 无"立即判负"返回通道，post_stop() 会停整个 tasker 且任务记为成功。改动（stagenum.py 的 return 参数/StageMatchFailFast 异常类、3 条单测、docstring）已全部还原（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py）
- 2026-09-02 [新增] 锚点担保单字符 H≡1-1（锚点单H档）：斜体 `1-1` 三笔画形似 H，实机存在整串读作单 `H` 的形态；本帧锚点已检出时，映射后 strip 为单 `1` 且已通过锚点过滤（邻近锚点）的框允许中 1-1（expected 限 (1,1)）；无锚点/锚点未检出维持"单位数不认"防计数误中。用户拍板：`HI` 维持归 1-11 不动（纯数字 `-11` 路径与字母映射文本层不可分），单 H 仅在锚点检出时放开。顺带统一 stage-0/stage-1 匹配入口为 `full_match`（锚点尾段档对框内重读同样生效）。新增 3 条单测（邻近 H 中 1-1/无锚点 H 不认/非 1-1 字段不中）先红后绿，全量单测 + E2E 全绿（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py）
- 2026-09-02 [修复] 宽松匹配新增"映射后严格解析"档，消除 `H-1` 误中 1-11：斜体 `1` 误读字映射（H→1）后若文本可严格解析出关卡号（`H-1`→`1-1`→(1,1)），直接按解析结果与 expected 比对，不再落入尾段兜底档被数字串 `11` 抢去 1-11；真丢前导的 `-11`（映射后仍不可解析）维持尾段档不变。原 `parse_stage(candidate)` 冗余检查删除（candidate 可解析 ⇒ mapped 必可解析，上游已拦）。无分隔符的 `HI`/`HII` 文本层不可分，维持"归 1-11、点击位置兜底"取舍。新增 6 条单测（H-1 双向、H-11 双向、1-1 经映射档、-11 回归）先红后绿，全量单测 + E2E 全绿（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py）
- 2026-09-02 [修复] 锚点尾段拼接误中 + 全档混淆面梳理：实机 `CLEAR1-2`（CLEAR 标签与 1-2 粘连框）被锚点尾段档 `_digits` 全串拼接成 "12" 误中 1-12；修为取**最后一个数字组**（`re.findall(r"\d+")` 取末组）按 int==expected 尾段比对——`CLEAR1-2`→2 中 1-2、`EVENT 12`→12 中 1-12、`EVENT 1`→1 中 1-1。梳理全部档位的 1-2/1-12 混淆面（均有单测锁定）：严格档元组全等不互中；宽松全等仅 ≥3 位；宽松尾段能严格解析者直接出局；锚点尾段取末组；轮巡长号码优先。已知接受边界：`H-1`（1-1 艺术字映射）走尾段档中 1-11，但点击位置仍是 1-1 行框，业务后果正确。另修 E2E 依赖丢失：原旧蓝皮页截图被外部目录清理，case1/2/4 改用项目内 `live_220232.png`（Stage List 页，锚点防错配的杂散消歧已由单测 ANCHOR_PAGE 覆盖），新增 4 条防拼接用例先红后绿，全量单测 + E2E 全绿（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、tools/stagenum_test/test_stagepre_e2e.py、DEVELOPMENT.md §10.2）
- 2026-09-02 [修复] absolute_checkeventpage/checkeventpage1 的 OCR ROI 由 [0,0,90,60] 加高为 [0,0,90,200]，修复链上识别不到"剧情活动"的问题：next 列表含多个 OCR 节点时框架走 batch OCR，合并区域由 ~1271×60 变为 ~1271×200；PaddleOCR 检测器归一化（长边 960）后条带高度从 ~45px 变为 ~150px，此前过窄条带使 DB 检测器 FPN 垂直分辨率退化、小字漏检（时灵时不灵），加高后链上稳定命中 score 0.9997（涉及：resource/base/pipeline/task/limitedevent/absolute.json）
- 2026-09-02 [优化] absolute.json 内 juveniledays 前缀批量改名为 absolute（213 处词边界替换：74 个节点 key、next/on_error/[JumpBack]/[Anchor] 引用、anchor 字段、`$__mpe_anchor_*`/`$__mpe_external_*`/`$__mpe_group_*`/`$__mpe_config_*` 键一并同步，config 的 filePath/filename 自动修正到 absolute.json；图片模板路径 `limitedevent/juveniledays/` 未动）；消除与 juveniledays.json 的全局重名，校验脚本全绿（涉及：resource/base/pipeline/task/limitedevent/absolute.json）
- 2026-09-02 [优化] absolute.json 内 p5 前缀批量改名为 absolute（234 处词边界替换 + claimp5→claimabsolute 9 处：节点 key、next/on_error/[JumpBack]/[Anchor] 引用、anchor 字段、`$__mpe_anchor_*`/`$__mpe_group_*`/`$__mpe_config_*` 键一并同步，config 的 filePath/filename 自动修正到 absolute.json；图片模板路径 `limitedevent/P5/` 未动）；消除与 p5.json 的全局重名，校验脚本全绿（涉及：resource/base/pipeline/task/limitedevent/absolute.json）

---

## v2.2.6 - 2026-08-31

---

## v2.2.5 - 2026-08-29

- 2026-08-27 [新增] 锚点框数字尾段匹配（EVENT x 关卡标题形态）：新活动页关卡标题为 `EVENT 1`（锚点字段与关卡号同框），原匹配层不认框内单位数（防 `5/5` 计数误中规则）致 1-1 全空。本帧锚点已检出时，含锚点字段的框同时作为关卡号候选——剥字母数字串按 int==expected 尾段匹配（1 位也认，锚点字段即担保；尾段比对自带消歧：`EVENT 1`→1≠11 不中 1-11、`EVENT 12`→12 中 1-12）；不配锚点/锚点未检出降级帧不启用此档，防误中规则不变。单测三用例（命中/消歧/无锚点不认）先红后绿，全量单测 + E2E 全绿；diag F 组实机 EVENT 1 页轮巡 1-12~1-2 全正确不中、1-1 第 1 试命中 `EVENT 1` score=0.82（新档位日志"整图/锚点尾段"）（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、tools/stagenum_test/diag_stagelist.py、DEVELOPMENT.md §10.2）
- 2026-08-27 [修复] Stage List 活动页 stage 系列全灭根因与语义整合：①根因——p5_canintoevent_副本2 锚点字段在该页 OCR 全不可靠（CLEAR 小字整页 det 不出、花体 event 碎读 EAE/TEAE）触发 stagepre"锚点未检出即未命中"前置闸门，叠加节点 roi [395,160,496,488] 裁剪致 det 严重退化（同片像素整图可读 `-10`/`event1-11`，裁后全灭）；②语义整合（用户定调：stagepre 是叠加兜底而非推翻原识别）——锚点检出时启用过滤消歧（防错配，现状保留），全部未检出时降级为无过滤原流程（不再卡死）；节点不存在/非法仍直接未命中（防配置笔误）；③节点 roi 改为 [300,130,700,530] 卡片整带（用户拍板方案 1 只改 roi）。经 git 考古确认 v2.2.4 仓库版 stagenum.py 与 v2.2.0 逐字节相同（stage 全演进未提交），当前工作区对原主流程零删改、stagepre 纯叠加。验证：单测改断言（锚点未检出→降级命中）先红后绿，全量单测 + E2E 全绿；diag F 组实机同款配置（stagematch + stagepre=limitedevent_stagepre + 新 roi）对游戏实时画面 1-12 正确不中、1-11 第 1 试严格命中 `event1-11` score=0.99；新 roi 下该页 OCR 读数大幅改善（`1-8`/`-9`/`1-10`/`event`/`CLEAR`/`event1-11` 均可读）。工具：新增 `live_probe.py`（游戏窗口实时截图+全图 OCR 探针）、`diag_stagelist.py`（stagenum/stagematch/stagepre 多层对照诊断）（涉及：agent/custom/reco/stagenum.py、resource/base/pipeline/task/test.json、tools/stagenum_test/、DEVELOPMENT.md §10.2）
- 2026-08-27 [修复] stagepre 取参失败实机问题根因：limitedevent.json 的 `limitedevent_stagepre` 节点把 `custom_recognition_param` 误写成 JSON 字符串（且串内 `VENT`/`EVEN` 缺前引号、本身是非法 JSON）→ `_extract_stagepre_cfg` 只认 dict 直接判无效、安全未命中。修复两处：①该节点 param 改回对象格式（expected 12 个 CLEAR/EVENT 大小写截断变体保留用户意图）；②`_extract_stagepre_cfg` 新增 str→`json.loads` 兜底兼容字符串型 param，`_load_stagepre_cfg` 警告文案按"节点不存在"与"节点存在但 param 无有效 expected"分开打，避免再把配置格式问题误导成节点缺失。单测新增字符串型/非法 JSON 用例，全量单测 + 离线 E2E 全绿（涉及：agent/custom/reco/stagenum.py、resource/base/pipeline/task/example/limitedevent.json、tools/stagenum_test/test_stagenum_units.py）
- 2026-08-27 [新增] stagepre 锚点过滤体系：新增 custom reco `stagepre`（锚点字段识别器 + 锚点配置载体），stagenum/stagematch 的 param 写 `"stagepre": "<节点名>"` 即经 `context.get_node_data` 跨节点拉取其 `expected`/`max_dist`，启用"数字框必须邻近锚点框（横向行带 y 相交 / 纵向列带 x 相交，间距 ≤ max_dist 默认 300）"的空间过滤；同步收紧匹配——纯 2 位数字只按 int==尾段（`11`/`12`/`10` 不中 1-1、`12` 不中 1-2），数字串全等仅保留 ≥3 位（`HII`→`111`≡`1-11` 旧页兜底）；锚点未检出/节点不存在时直接未命中（宁漏勿错）。单测全绿 + 离线 E2E（`test_stagepre_e2e.py`：只 stub `maa.agent.agent_server` 保住真实框架，真实 OCR + 真实 get_node_data）双实机截图通过——实证无锚点时旧蓝皮页会误中解锁条件横幅的 `[1-12故事」` 文本，加锚点后正确命中 No. 列 `12` 行（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、tools/stagenum_test/test_stagepre_e2e.py、DEVELOPMENT.md §10.2）
- 2026-08-27 [调查] p5_clickhard2 on_error 图根因：08-27 04:00 新活动（P5 联动）换皮，左上角"活动关卡"标签变小致 OCR det 只剩 35×5 碎条 → p5_swipe 锚点失效（非 stagenum 问题）；顺带实证 HARD 图标 OCR 读数为 "HaRD"/"HRD"、`EVENT 1` 大字可读（0.9+）可作为新锚点；产出离线 OCR 探针 `tools/stagenum_test/ocr_probe.py`（DbgController 缺 DLL 不可用，走 Win32Controller 任意窗口 + `post_recognition` 显式传图）；p5_swipe/p5_clickhard 用户确认无需修复（活动换皮属一次性事件，流程随活动维护），结项不挂起（涉及：tools/stagenum_test/ocr_probe.py）

---

## v2.2.4 - 2026-08-27

- 2026-08-25 [文档] 完善 README 使用文档：新增"程序组成"文件清单与启动链图解；autoMaaNikke.bat/.py、startnikke.ahk、DependencySetup bat 四个脚本逐一详解（流程、重试逻辑、launcher_cache.txt 缓存机制、ahk 可调参数表）；功能列表按 interface.json 展开为任务说明+可配置选项明细表；新增常见问题 FAQ（运行库缺失、路径缓存重建、WeGame 改版调按钮比例、加载期截图全黑等）（涉及：README.md）
- 2026-08-24 [新增] 合并 PR #5（ashi-koki）：新增 `autoMaaNikke.py`——`autoMaaNikke.bat` 的 Python 等价实现，供只接受 .py 的脚本调度器（如 OneDragon ScriptChainer）接入任务链；行为与 bat 一致：管理员校验 → startnikke.ahk 拉起游戏并轮询 nikke.exe → 守候 MaaNikke.exe 退出；进程名精确匹配，比 bat 的子串匹配更严谨；发版模板同步收录该文件，zip 顶层条目数 16→17（涉及：autoMaaNikke.py、F 盘发版模板、.kimi-code/skills/maanikke-release/SKILL.md）

---

## v2.2.3 - 2026-08-24

---

## v2.2.2 - 2026-08-22

- 2026-08-22 [优化] SubTask 默认参数调整为 `continue=true / strict=false`（尽力而为：子任务失败仍全部跑完、节点算成功走 next），与 M9A 原版默认（一败即停+整体失败）区分；失败判定等其余语义仍与 M9A 一致；limitedevent 节点既有显式参数与新默认相同，无需改动（涉及：agent/custom/action/my_actions.py、DEVELOPMENT.md）
- 2026-08-22 [优化] SubTask 还原为 M9A 原版语义（移植自 M9A `agent/custom/action/general.py`）：`sub` 改为必填非空列表，砍掉"缺省取本节点 next 当列表"的自动模式及配套 `override_next` 清空；默认参数回归原版——`continue` 默认 false（一败即停）、`strict` 默认 true（任一失败则节点整体失败走 on_error）；`run_task` 返回 None（任务不存在/启动失败）恢复为静默放过不计失败；砍掉 ▶/✅/❌ 边界日志与末尾汇总，只在出错时打 `[SubTask]`；limitedevent 节点同步适配：三个子任务挪入显式 `sub` 列表，显式写 `continue:true, strict:false` 保持原"尽力而为"行为，next 改指 `limitedevent_end` 收尾（涉及：agent/custom/action/my_actions.py、resource/base/pipeline/task/example/limitedevent.json、DEVELOPMENT.md）
- 2026-08-22 [调查] SubTask 子任务在 MaaLogAnalyzer 任务视图不可见的根因查明：`run_task` 内层任务有独立 task_id，节点级事件（PipelineNode/Recognition/Action，含完整 details JSON）照常全部进原生日志，但框架不为内层任务发 `Tasker.Task.Starting/Succeeded` 包装事件（实测 debug/maafw.log：task 200000001/200000003 有、内层 200000002 无）；MaaLogAnalyzer 按任务分段展示，内层节点事件归不进任何任务故不显示——框架原生行为，agent 侧无法补发。缓解路径：GUI 日志 `[Node]`/`[SubTask]` 行齐全；工具全文搜索视图可搜到子任务事件；要任务视图完整识别需把子流程改为 GUI 任务列表顺序勾选执行。后续查证：上游 issue MaaXYZ/MaaFramework#900（2025-11-30 起 open 无修复进展），main 分支（>5.13.0-beta.2）Context::run_task 源码仍无 Tasker 通知——**非版本锁定问题，升级 maafw 也解决不了**，且运行时原生库随 MFAA 发布非 pip 可升。§13 新增第 15 条坑点，§10.3 与 SubTask docstring 同步标注（涉及：DEVELOPMENT.md、agent/custom/action/my_actions.py）
- 2026-08-22 [优化] SubTask 增子任务边界日志：每个子任务开始（`▶ i/N`）/完成（`✅ +耗时`）/失败（`❌ +耗时`）逐条打印，末尾汇总"已执行 x/N，失败 y"——实测确认 `run_task` 子任务内部节点的 `[Node]` 日志经 context sink 照常完整输出（用户误以为不显示），但节点流里缺子任务归属边界，现 grep `[SubTask]` 即可定位每个子任务的结局；11 场景测试全过；DEVELOPMENT.md §10.3 同步补充 sink 覆盖事实（涉及：agent/custom/action/my_actions.py、DEVELOPMENT.md）
- 2026-08-22 [修复] SubTask 自动模式兼容框架规范化的 next 条目：`get_node_data` 返回的 `next` 实为 `[{"name": ..., "anchor": ..., "jump_back": ...}]` 对象列表（非字符串列表），此前全部判为"无效任务名"跳过 → 默认 continue/strict 下节点秒成功、清空 next，任务"刚点开始即结束"（limitedevent 实测暴露）；现复用 NextBurst 的 `_resolve_next_entry` 解析（字符串 / [JumpBack] / [Anchor] / 对象形式通吃），全解析不出才报错；测试补对象形式场景，11 场景全过（涉及：agent/custom/action/my_actions.py、temp/test_subtask.py、DEVELOPMENT.md）
- 2026-08-22 [修复] `parse_params` 兼容框架对缺省 custom param 传 JSON null（字符串 `"null"`）：此前 `json.loads("null")` 得 None，一律抛"参数必须是对象：NoneType"，导致**所有不写 param 的 custom 节点必败**（SubTask 挂 limitedevent 节点自动模式实测暴露，CheckWeekday 无参调用等同陷阱）；现 null 按无参返回 `{}`，必填键场景仍抛"缺少必填字段"；DEVELOPMENT.md §8.4/§13.2 同步补充该事实；测试补 `"null"` 场景，10 场景全过（涉及：agent/utils/params.py、temp/test_subtask.py、DEVELOPMENT.md）
- 2026-08-22 [优化] SubTask：`sub` 缺省时自动取本节点当前 `next` 作为子任务列表（兼容 str/list），跑完 `override_next` 清空本节点 next 防框架二次执行（自动模式下子任务跑完即任务线收尾）；默认参数翻转——`continue` 默认 true（失败后继续跑完）、`strict` 默认 false（有失败节点仍算成功走 next）；`run_task` 返回 None（任务不存在/启动失败）由静默放过改为计入失败；docstring 补失败判定与四组合效果说明；fake-context 单测 9 场景通过（涉及：agent/custom/action/my_actions.py、DEVELOPMENT.md、temp/test_subtask.py）
- 2026-08-22 [优化] NextBurst 截图失败兜底：某试 `post_screencap`/`cached_image` 抛 RuntimeError 时按当次未命中处理、`continue` 进下一试（循环自带重拍，瞬态截图故障不再掀桌）；同日删除 `multitry` custom reco（本日早些时候新增、未发版即撤——确定用不到，NextBurst 挂父节点的形态已覆盖其场景；其文档条目与单测一并移除，DEVLOG 原 [新增] multitry 条目同步撤下，防误进发版 changelog）（涉及：agent/custom/action/my_actions.py、agent/custom/reco/my_reco.py、DEVELOPMENT.md、temp/test_burst_screencap.py）
- 2026-08-22 [修复] NextBurst 重截图调用由 `controller.screencap()` 改为 `post_screencap().wait()`+`cached_image`——`Controller` 类本无 `screencap` 方法（那是 `CustomControllerAgent` 自定义控制器接口的抽象方法），原写法运行时会 AttributeError（Pylance reportAttributeAccessIssue 报错属实）；与 recodatebase/stagenum 既有写法对齐（涉及：agent/custom/action/my_actions.py）
- 2026-08-22 [新增] `NextBurst` custom action：挂在父节点 action 槽位的 next 候选突发扫描（候选节点零改动）——next1 连试 `tries` 次（默认 5，每次重截图）全空再扫 next2……；命中即 `override_next` 把命中者提到队首（其余候选保留）交还框架原生进入，一轮全空不 override、交还原生轮巡至 timeout→on_error；候选默认读 `get_node_data(本节点).next`（支持 [JumpBack]/[Anchor]/对象形式），也可用 `nodes` 参数指定；每试前查 `tasker.stopping`；fake-context 单测通过（涉及：agent/custom/action/my_actions.py、DEVELOPMENT.md）

---

## v2.2.1 - 2026-08-21

---

## v2.2.0 - 2026-08-20

- 2026-08-20 [优化] stagematch 临时数据库语义改为"确认删除制"（用户实机验证后提出）：命中字段标记为"最近待确认"——替换式单标记（新命中顶掉旧标记）且标记不妨碍识别（未删除字段每轮仍全扫，点击未生效/战斗未完成等未确认场景自动重试，根治原"标记即跳过"导致点击未生效时该关被永久跳过的问题）；仅后续节点明确确认未开放/已通关时 stagematchdel 才删除当前标记（至多一个，不再批量删）；db_remaining 语义变为未删除字段总数；DB 生命周期单测链重排并新增单标记替换断言，全绿（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、DEVELOPMENT.md）
- 2026-08-20 [优化] 同步 juveniledays 的 OCR 词条：bigevent/smallevent/p5 三个文件的 `_12_have_end`、`_12_no_end` 节点 expected 末尾各补 `NONE`/`None`/`none` 三条（共 6 节点），校验脚本全绿（涉及：resource/base/pipeline/task/example/bigevent.json、example/smallevent.json、limitedevent/p5.json）
- 2026-08-20 [优化] stagenum 尾段兜底扩展纯数字无前缀形态（小活动页 STAGE LIST 关卡号显示 `01`~`12`，实机截图确认）：整框纯数字且 ≥2 位时按 int==expected 尾段命中（`01`≡`1-1`、`12`≡`1-12`，expected 仍统一写 `1-x`，无需开关，1-x 页与纯数字页通吃）；一位纯数字不认，防 `5/5`/`6天8小时` 类文本拆框误中；纯数字 `11`/`12` 与 `1-1`/`1-2` 丢分隔符形态存在文本层歧义，由 stagematch 长号码优先的既定顺序消解（旧断言同步改写）；单测加纯数字尾段断言组 + 小活动页读数集成用例，全绿（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、DEVELOPMENT.md）
- 2026-08-20 [新增] tools/stagenum_test/grab_window.py：临时调试工具，maafw Win32Controller 直连游戏窗口截图（后台窗口可截），存 shots/game.png（涉及：tools/stagenum_test/）

---

## v2.1.9 - 2026-08-19

- 2026-08-19 [优化] juveniledays.json 内 smallevent 前缀批量改名为 juveniledays（179 处：节点 key、next/on_error/[JumpBack]/[Anchor] 引用、anchor 字段、`$__mpe_anchor_*`/`$__mpe_sticker_*` 键一并同步；图片模板路径未动，本就以 juveniledays 命名）；消除与 example/smallevent.json 的全局重名冲突，校验脚本全绿（涉及：resource/base/pipeline/task/limitedevent/juveniledays.json）

---

## v2.1.8 - 2026-08-16

- 2026-08-16 [修复] RotatedOCR 命中后点击位置偏移：`_map_to_original` 逆旋转方向取反，非 0° 命中坐标被镜像（±44° 偏差近百像素）；修正后合成图数值回归全角度误差 ≤1.4px。另修复 test.json 一处字符串式 `custom_recognition_param`（涉及：agent/custom/reco/my_reco.py、resource/base/pipeline/task/test.json）
- 2026-08-16 [新增] stagematch 进程内存态临时数据库（与 my_reco datebase 体系代码独立，供后续删除 recodatebase）：首次进入以本节点 expected 按序建库（去重，识别顺序=入库顺序）、命中字段只标记不删除（detail 增 db_remaining）、库存在时忽略各节点 expected 只按库顺序识别未标记字段、全部完成返回未命中作 pipeline 退出信号；新增 custom action `stagematchdel`（删除全部被标记字段，幂等）/ `stagematchclear`（整库清空，幂等；库随 agent 子进程退出自动销毁），均定义在 stagenum.py（reco 注册链导入即注册，注册文件零改动）；单测补 DB 生命周期 7 步用例（patch_recognize_one 加 reset_db 开关隔离模块级状态）（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、DEVELOPMENT.md）
- 2026-08-16 [优化] stagenum 引擎重构为 det-first（根治新活动页全灭：该页 ROI 右侧角色立绘的深色像素把自建像素切割的行投影粘成 346px 巨带、词组全灭，且尺寸预筛按旧页小字体调的 w≤40/h≤24 误滤新页 55×25 大字体）：stage-0 整图 OCR 直配（det 框+rec 文本逐条归一匹配）+ stage-1 含数字框紧裁剪原图/提取图重读兜底；新增尾段匹配规则（`-11`≈`1-11`、`-09`≈`1-9`，能严格解析的候选不走尾段防 `1-1` 撞 `1-11`）；删除 `_runs`/`find_word_groups` 及 merge_gap/max_candidates/minmax 参数（variants 语义变为提取变体顺序，默认 otsu,dark,bright）；单测改用两页实机真实 OCR 读数回归，e2e 脚本标记待重写（FakeContext 无 det）（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、tools/stagenum_test/test_stagenum_e2e.py、DEVELOPMENT.md）
- 2026-08-16 [优化] test.json 测试节点 `killthelord_into11_副本56_副本1` 从 stagenum 单字段改为 stagematch 全范围顺序识别：expected 1-12→1-1 降序（数组顺序即优先级）、tries_per_field=1（每试本就会重截图，12 字段 × 3 试会拖爆 timeout）、timeout 20s→60s（12 字段全扫一轮最坏约 25s）（涉及：resource/base/pipeline/task/test.json）
- 2026-08-15 [优化] stagenum `_ocr_texts` 子结果 box 改为 getattr 防御式取值（无 box 的子结果跳过）：消除 Pylance 对 RecognitionResult Union 类型（And/Or 成员无 box）的静态误报，运行时行为不变（涉及：agent/custom/reco/stagenum.py）
- 2026-08-15 [新增] stagematch custom reco：按 expected 数组顺序轮巡识别关卡字段（recodatebase 骨架 × stagenum 引擎）——每字段默认 3 试且每试重截图、一轮全空触发可选 action_node、全轮空返回未命中交框架重试；重构提取 `_recognize_one`/`_parse_engine_params`（stagenum 行为不变）；编排单测纯 python 覆盖；test.json 加 `stagematch_ordertest` 节点 + interface.json 加 `test2` 入口（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py、resource/base/pipeline/task/test.json、interface.json、DEVELOPMENT.md）
- 2026-08-15 [优化] stagenum 识别核心提取为模块级 `_recognize_one` / `_parse_engine_params`（供后续 StageMatch 复用），`StageNum.analyze` 改为 `_wrap` 委托，对外行为不变；新增 numpy-only 提取回归单测（合成图 + monkeypatch OCR）（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py）
- 2026-08-15 [修复] stagenum 实机不命中 1-11：本页艺术斜体 "1" 被 rec 整串误读（原图恒读 "HII"、提取图读 "11" 丢字形），宽松匹配升级为误读字归一（I/l/|/!/i/H→'1'）后比数字串，且原图枪同样启用；两道保险防误中——映射后残留其它字母直接出局（"EVEIT HI"→"111" 误中洞由新增单测抓住）、数字串须完全相等（"HI"≠"1-11"）；失败路径新增每组两枪读数日志（涉及：agent/custom/reco/stagenum.py、tools/stagenum_test/test_stagenum_units.py）
- 2026-08-15 [优化] 清理 digits 模型链路：删除 `tools/ocr_digits/` 训练工具链（9.2GB，含模型产物/合成数据/PaddleOCR/venv）、test.json `新建节点33`（digits 测试节点）、DEVELOPMENT.md §13 digits 条目；§13 新增第 14 条（识别子结果 box 是 list 的坑）；§10.2 登记 stagenum；stagenum 离线测试迁至 `tools/stagenum_test/`（自足化，不再依赖被删工具链；需 numpy+opencv-python+onnxruntime 环境）（涉及：tools/、DEVELOPMENT.md、resource/base/pipeline/task/test.json）
- 2026-08-15 [修复] stagenum 实机报错 `'list' object has no attribute 'x'`：绑定层 OCRResult.box 实为 list [x,y,w,h]（dataclass 不做类型转换），新增 `_box_xywh` 兼容取值；e2e fake 同步改为 list 形态防回归（涉及：agent/custom/reco/stagenum.py）
- 2026-08-15 [新增] stagenum custom reco：活动 STAGE LIST 关卡号（1-1~1-12）自动定位识别——前景掩码（bright/dark/otsu 级联）切词组 + 原图紧裁剪 OCR（默认模型）+ 归一化匹配（兼容 1-01；提取图兜底+宽松数字匹配救回连字符丢失场景；5/5 计数器不误中）；离线验收新图 1-6~1-11、旧图 1-1~1-3 全中；test.json 测试节点接入（涉及：agent/custom/reco/stagenum.py、agent/custom/reco/__init__.py、resource/base/pipeline/task/test.json、docs/superpowers/specs|plans）
- 2026-08-15 [调查] digits 自训数字 OCR 模型路线废弃：曾完成训练（SVTR_LCNet，黄底计数标签真实集 84/84）但从未真正接入仓库；在活动 STAGE LIST 艺术斜体关卡号上实测全误读，确认对本项目识别场景无用。教训：官方 PP-OCRv5 大模型 + 紧裁剪词组是更优路线（已由 stagenum 采用）（涉及：tools/ocr_digits（已删）、DEVELOPMENT.md）
- 2026-08-13 [文档] 补充原生多结果选择能力说明：同一字段多处命中时 `order_by: "Vertical"` + `index: 0/-1` 即取最上/最下一个，"字段多点选取"需求确认走原生方案、不做 custom reco（涉及：DEVELOPMENT.md §5）
- 2026-08-11 [文档] 文档体系重构：AGENTS.md 精简为常驻入口（速览/目录/按需读取规则/坑点速查/留痕规则），详细开发内容迁至 DEVELOPMENT.md，新增 DEVLOG.md 留痕机制（涉及：AGENTS.md、DEVELOPMENT.md、DEVLOG.md、.kimi-code/skills/maanikke-release/SKILL.md）
- 2026-08-11 [调查] "截图用时过长+截图全黑"排查结论：游戏手动重启后的加载期不产帧，FramePool 等满约 2s 帧超时返回残留黑帧并误触发 PseudoMinimizeHelper；游戏进大厅后自愈（23ms），非代码 bug，无需修复（已沉淀为 DEVELOPMENT.md §13 第 13 条）

---

## v2.1.7 - 2026-08-10

> 当前版本线。v2.1.7 及更早版本的改动记录见 `resource/announcement/Changelog.md` 与 git 历史；本文件自此线开始留痕。
