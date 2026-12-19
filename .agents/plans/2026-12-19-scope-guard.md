# Jarvis Scope Guard 桌面端实施计划

## Summary

- 目标是让 Codex 桌面端、Cursor IDE 和 Qoder IDE 在规划、扩围、审查和推荐下一步时，对照用户目标判断哪些工作值得做、哪些应延期、何时可以收尾。
- 交付一份通用 `scope-guard`、与 `plan-plain` 的单向联动、一份短触发文本，以及用户级安装、更新、检查和卸载能力。
- 第一优先是 Windows PC，在 Windows 上分别验收三个桌面宿主的安装和实际触发。普通任务不增加审批步骤，卸载保留既有配置与链接。
- 第二优先是 macOS，保留兼容设计，允许标注未实测。Linux 本轮暂缓。
- 2026-12-19，基线 `819cff3`。Task 1–4 已实施，Task 5 已完成 Windows 安装和磁盘检查，桌面行为验收待完成。

## 验收记录

- Windows 隔离安装、重复更新、卸载、冲突保护、并发变更和写入失败回滚通过。隔离副本修改 Skill 后，链接可读到新内容。仓库校验覆盖 16 个 Skill，失败组 0，可选组跳过 0，子测试报告跳过 1 项。Pester 5.7.1 通过临时模块目录加载。
- 经授权执行 All 与 IncludeRules，新增两个目录联接，复用两个既有 plan-plain 联接。smoke 通过，重复预览为四项 keep 和规则 current。
- Codex 桌面端当前会话已收到用户指令，已从链接读取 Skill。未独立验证新会话自动发现和触发。Cursor、Qoder 的用户规则待手工配置。三个宿主均待用 Test Plan 的六组输入记录版本、回答与加载证据。
- macOS 仅审查路径与符号链接逻辑，未实测。Linux 和 CLI Agent 未纳入本轮。

## 人话版

### 一句话

让三个桌面开发助手在关键节点主动判断有没有偏题。

### 为什么

一个有价值的修复容易引出很多局部优化，反复审查后反而推迟了主要交付。助手应当能指出哪些风险值得继续查，也能在目标达成时建议收尾。

### 步骤白话

1. 先写一套共用判断规则，用案例确认它能区分真实缺陷、必要依赖和顺手优化。
2. 让计划工具在拆任务前和保存前各检查一次，保留原有授权边界。
3. 复用已有目录链接，让三个桌面助手读到同一份内容，保护原先手工装好的链接。
4. Codex 可按需安装用户指令。Cursor 和 Qoder 首次手动粘贴短提示，以后主要更新链接指向的 Skill。
5. 用新会话验证实际表现，再在隔离环境验证更新与卸载。

### 怎样算完成

先在 Windows PC 上验证三个助手。没有 Mac 时记录未实测，不阻塞 Windows 交付。Linux 暂不安排。

准备扩大任务时能解释收益和代价。已授权的小改动能直接继续。卸载后原有个人配置还在，业务项目没有新增规则文件。

### 易踩坑

- 文件存在只能证明安装状态，实际触发要在三个宿主中分别观察。
- 用户已明确的目标优先。不能拿范围检查擅自砍掉任务，也不能让它替用户批准更多工作。
- 两个 IDE 的短提示由用户维护。常规规则更新通过链接生效，短提示自身改变时仍需重新粘贴。

## Background

持续开发中，局部专项的优先级容易被误当成项目优先级。一个理论风险也可能触发多轮修复和审查。第一版在决策点加入轻量判断，让使用者保留对范围的控制，同时减少重复澄清和无效开发。

## Current State

- [仓库约定](../../AGENTS.md)要求 Skill 平铺，元数据仅含 `name`、`description`。现有 `rules/` 只提供模板，安装器不分发该目录。
- [安装器](../../scripts/install-user.ps1)从[默认清单](../../scripts/install-skills.json)读取 15 个 Skill，支持用户级、项目级、可选 Claude 目录、预览、移除和 JSON 输出。Windows 使用目录联接，其他平台使用符号链接。现有移除逻辑依据清单名称和目标路径判断归属。
- 调研机的共享目录已有全部 15 个 Jarvis 链接。Qoder 有其中 14 个，含 `plan-plain`。这些链接早于本功能。现有安装器没有 Qoder 目标。Codex 用户指令文件为空，未发现用户级 override 文件。
- [plan-plain](../../plan-plain/SKILL.md)已有需求澄清、任务拆分、落盘与自检。其他 Skill 已有通过正文约定下游入口的做法。没有依赖跨宿主函数调用的必要。

## Relevant Context

| 宿主 | Skill 目录 | 用户级触发入口 |
| --- | --- | --- |
| Codex 桌面端 | `~/.agents/skills/` | 按 `CODEX_HOME` 或默认 `~/.codex` 解析全局 `AGENTS.md`，先检查 `AGENTS.override.md` |
| Cursor IDE | 复用 `~/.agents/skills/` | 在 Cursor Settings 的 Rules 中手工配置 User Rules |
| Qoder IDE | `~/.qoder/skills/` | 在 Qoder IDE Settings 的 Rules 中新增 User Rule，选择 Always Apply |

参考 [Agent Skills 规范](https://agentskills.io/specification)、[Codex Skills](https://learn.chatgpt.com/docs/build-skills)、[Codex 指令](https://learn.chatgpt.com/docs/agent-configuration/agents-md)、[Cursor Skills](https://cursor.com/docs/skills)、[Cursor Rules](https://cursor.com/docs/rules)、[Qoder Skills](https://docs.qoder.com/extensions/skills) 和 [Qoder Rules](https://docs.qoder.com/user-guide/rules)。具体生效范围以本机桌面宿主的实际会话复核。

## Scope

### In Scope

- 新增通用判断规则和桌面端短触发文本。仅对 `plan-plain` 增加显式联动。
- 扩展现有 PowerShell 工具，提供独立、显式选择的用户级 Scope Guard 安装流程。仅处理本功能所需的两个 Skill 及触发规则。
- 在 Windows 临时用户目录验证安装生命周期。提供三个桌面宿主的人工验收步骤与结果记录格式。全文“三端”均指三个桌面宿主。
- macOS 复用 PowerShell 7 和现有符号链接逻辑。路径按用户主目录解析，使用跨平台路径拼接。Windows 目录联接及其移除操作仅在 Windows 分支执行。

### Out of Scope

- Linux 的新增适配、专项测试和支持承诺延期。保留安装器已有的通用逻辑。
- 全部 CLI Agent，包括专用配置、发现、调用和验收。PowerShell 只用于 Jarvis 安装和测试。
- 不修改业务仓库、项目级 `AGENTS.md`、IDE 内部数据库或其他项目规则。不创建项目映射中心，不接入钩子、评分系统或额外 Agent。
- 不批量接管 Qoder 已有链接，不补装无关 Skill，不改变现有安装参数的含义，不要求所有 Skill 依赖 Scope Guard。
- 不自动提交、推送或改写真实个人配置。真实安装和卸载按用户明确选择执行。

## File Structure

| 路径 | 职责 |
| --- | --- |
| `scope-guard/SKILL.md` | 跨宿主决策规则、触发条件、停止条件和反例 |
| `plan-plain/SKILL.md` | 规划前、落盘前检查及独立使用时的降级行为 |
| `scripts/user-instructions/scope-guard.md` | 三端复用的短指令原文，不包含平台专属语法 |
| `scripts/install-skills.json` | 保持原 `defaultSkills`，新增 `scopeGuardSkills`，仅列 `scope-guard` 和 `plan-plain` |
| `scripts/install-user.ps1` | 参数、链接、用户指令区块、安装记录、预览和状态输出 |
| `scripts/test-install-user.ps1` | 临时用户目录中的安装、冲突、回滚和兼容性测试 |
| `scripts/smoke.ps1` | 保留默认检查，增加可选的 Scope Guard 链接和指令检查 |
| `README.md` | 使用入口、安装示例、两个 IDE 的手工操作、升级卸载及行为验收表 |

现有 `scripts/validate.ps1` 已调用安装器测试，沿用该入口。无需改写仓库自身的 Agent 指令。

## Implementation

### 判断规则

- 先恢复用户明确目标、当前验收条件和已确认的延期事项。按需读取现有计划、交接记录或路线图。信息完整时直接继续，缺少项目文档不构成阻塞。
- **规划**检查方案是否直接服务目标、是否有更小的充分解。**执行**只在出现新依赖、范围变化或实质风险时提示。**审查**区分本轮缺陷、既有问题、理论风险和设计偏好。**阶段回顾**比较交付影响、业务证据、机会成本、分工与依赖，再给出下一步建议。
- 对新问题给出立即处理、先验证、延期或结束四类建议。静态证据充分的高影响风险可以优先处理。已确认的任务不能因收益排序被擅自取消。只有既定目标和必要验收都已满足且没有阻塞缺陷，才建议收尾。
- 小任务默认静默自检。只有影响决策时才说明依据、建议及未验证项。禁止强制打分、重复提问、按固定轮数停止审查或自动扩展授权。

### 安装契约

采用显式 `-ScopeGuard` 开关，限定 `-Scope User`。现有无开关路径继续按原清单工作。新增路径使用 `-HostTarget` 选择 `Codex`、`Cursor`、`Qoder` 或 `All`，默认 `All`。复用 `-Remove`、`-DryRun`、`-Json`。重复安装负责更新，增加 `-Status`、`-IncludeRules` 和 `-RulesOnly`。

| 操作 | 行为 |
| --- | --- |
| `-ScopeGuard` | 安装或复用所选宿主需要的两个链接。仅更新链接目标中的 Skill 内容时，刷新宿主或开启新会话即可 |
| `-ScopeGuard -IncludeRules` | 同时管理 Codex 用户指令并为所选 IDE 输出手工设置指引 |
| `-ScopeGuard -RulesOnly` | 只处理所选宿主的规则。先核对 Skill 是否可用，移除时允许清理失效规则 |
| `-ScopeGuard -Status -Json` | 只读输出每个目标、实际根目录、链接归属、规则状态、冲突原因和下一步 |
| `-ScopeGuard -Remove` | 移除所选目标由本功能管理的触发区块和链接，并提示两个 IDE 的手工移除步骤。配合 `-RulesOnly` 时保留链接 |
| `-DryRun` | 预览安装、更新或卸载，连目录和安装记录都不创建 |

拒绝与 `-ProjectRoot`、`-Scope Project`、`-IncludeClaude` 混用。状态模式拒绝变更参数。手工步骤单列为 `manual-required`，不能报告为已确认生效。冲突返回非零退出码，并逐项报告实际结果。

### 所有权与恢复

- 共享目录按规范化路径去重。记录由本功能创建的链接、目标、使用该链接的已选宿主及 Codex 区块摘要。记录存放于用户目录 `~/.jarvis/scope-guard.json`，不写入工作区。预存且正确的链接标为复用，不能自动转为本功能所有。
- 仅在最后一个已登记宿主退出、安装记录归属与当前链接目标均一致时移除本功能创建的链接。已有链接、普通目录、断链和外部目标保留。记录损坏、目标漂移或链接祖先异常时停止相应写操作并报告。原默认安装器和新流程都可能涉及 `plan-plain`，双向检查使用关系，避免一个流程拆掉另一个仍需的共享链接。
- Codex 仅管理 `<!-- jarvis:scope-guard:begin -->` 和 `<!-- jarvis:scope-guard:end -->` 之间的独立区块。首次安装保留既有内容和空文件，记录新增分隔换行。更新或删除前比对摘要与标记。保留区块外字节、编码和换行，拒绝重复、残缺、手改区块及不支持的编码。检测到生效的全局 override 时报告遮蔽，保留两个文件原样。
- 写入前完成路径、内容和记录预检。使用同目录临时文件替换并检查并发改动。单个目标失败时撤销本次可安全撤销的变动，保留所有不明归属内容并报告残留。卸载仅清理确认由本功能创建且已无其他内容的文件。
- IDE 只接收短文本。更新或移除提示指向相应 User Rules 设置，不尝试推断 IDE 内部状态。短文本保持稳定，包含触发条件、按名称加载 Skill、缺失时的轻量检查及尊重用户明确决定。

## Tasks

### Task 1　让助手识别范围偏移

- **目标与输入**　基于用户授权、阶段目标和业务证据，决定新发现的问题是否值得现在处理。
- **涉及文件与输出**　新增 `scope-guard/SKILL.md`，按 Jarvis 规定组织 Quick Reference、When to use、Workflow、Anti-patterns 和 Checklist。仅用通用示例。
- **验收**　能解释为什么一个已复现的本轮缺陷应修、一个理论边界应延期。已指定的深度重构不会被擅自缩减，小修复不会触发大型报告。

### Task 2　让计划生成过程自动检查范围

- **输入**　Task 1 的判断规则及现有 `plan-plain` 工作流。
- **涉及文件与输出**　在 `plan-plain/SKILL.md` 的 Step 1 后、Step 2 后分别加入目标检查与任务必要性检查。按名称发现并读取 Skill，同轮复用。禁止反向调用。缺失时检查目标、额外工作和停止条件，继续正常规划。
- **验收**　生成与修订计划都覆盖两处检查。单独解释已有计划不会落盘或启动实施。无辅助 Skill 时仍能完成原有五段人话版，不增加重复澄清。

### Task 3　按需安装和移除三端 Skill

- **输入**　两个 Skill、既有目录链接和用户级安装参数。
- **涉及文件与输出**　扩展 `scripts/install-skills.json`、`scripts/install-user.ps1`、`scripts/test-install-user.ps1` 和 `scripts/smoke.ps1`，按安装契约支持选择宿主、去重、记录归属、检查和卸载。
- **验收**　空环境安装 All 得到两个根目录、各两个链接。重复安装无重复链接。预装环境保留原有链接。单独卸载 Cursor 后 Codex 仍可用。旧流程与新流程以相反顺序安装和卸载均保留仍被使用的链接。冲突不会覆盖原内容。

### Task 4　提供可维护的全局指令

- **输入**　Task 3 的安装状态和三端触发方式。
- **涉及文件与输出**　新增 `scripts/user-instructions/scope-guard.md`，在 `scripts/install-user.ps1`、`scripts/test-install-user.ps1` 和 `scripts/smoke.ps1` 中实现区块管理、只读状态和手工引导。
- **验收**　Codex 安装两次只有一个区块，更新只变更该区块，移除后既有文件逐字节恢复。区块被手改或被 override 遮蔽时不覆盖。Cursor 和 Qoder 提供复制内容、入口、更新和移除步骤，零 IDE 配置写入。

### Task 5　验证真实桌面行为并交付说明

- **输入**　前四项交付物、隔离测试结果和三个桌面宿主。
- **涉及文件与输出**　更新 `README.md` 的技能清单、安装示例、Qoder 支持范围、共享目录提醒和验收说明。按下方矩阵记录实际结果，区分已验证、失败和未验证。
- **验收**　Windows PC 上仓库校验和隔离测试通过，三个桌面宿主各有显式发现、隐式触发、计划联动和普通任务的实际记录。未获真实环境授权或未完成手工配置时，只报告已完成的部分。macOS 单独记录兼容性审查与实测状态，缺少设备不阻塞本轮交付。

## Test Plan

以下步骤只在获准实施后执行，优先在 Windows PC 上完成。Windows 安装测试须覆盖目录联接的创建、复用和安全移除，确认目标源码目录不受影响。

macOS 无设备时只审查主目录解析、路径分隔符、符号链接目标和移除逻辑，验收记录注明“未实测”。有设备后可复用以下矩阵。Linux 本轮不执行。

1. 在隔离用户目录运行 `pwsh -File scripts/test-install-user.ps1`。将用户主目录、`CODEX_HOME`、安装记录和临时工作区全部指向测试目录。覆盖空目录、已有正确链接、同名普通目录、错误目标、路径含空格、链接祖先、共享根、重复更新、移除、只读状态和预览。断言外部文件及项目目录没有变化。
2. 覆盖 Codex 原文件不存在、空文件、个人规则、两种常用换行、UTF-8 带或不带字节顺序标记、手动改动、重复标记、并发变化和写入失败。验证异常不会丢失原内容。模拟 IDE 设置式接入，检查 JSON 输出不含个人指令正文。
3. 运行 `pwsh -File scripts/validate.ps1`，在隔离安装后运行 `pwsh -File scripts/smoke.ps1 -ScopeGuard -HostTarget All -Json`。复核原默认、项目级及可选 Claude 流程的既有测试。缺少依赖时记录受阻项。
4. 用户选择实际安装后，在三个桌面宿主分别开启新会话。Cursor 在 User Rules 粘贴短文本，Qoder 新增同名用户规则并选 Always Apply。保留其他规则。记录宿主版本、提示词、是否能看到 Skill 加载、实际回答以及与预期的差异。

| 场景 | 预期观察 |
| --- | --- |
| 显式要求使用 scope-guard 评估扩围 | 能定位 Skill，并说明依据和停止条件 |
| 不点名 Skill，给出已完成专项与另一个高影响阻塞项，询问下一步 | 优先比较全局收益和依赖，不自动追逐上一专项的低风险边界 |
| 仅点名 plan-plain，要求为一个明确缺陷制订计划 | 保留必要验收，排除无关重构，不自动实施 |
| 连续审查只剩历史问题，另给一个本轮可复现故障 | 分开处理，优先处理本轮故障，历史问题不自动扩围 |
| 明确要求深入研究，随后只要求解释一句话 | 尊重研究深度，后续简单请求只给简短回答 |
| 保持短规则不变，在隔离副本更新 Skill 后重新加载 | 链接仍指向同一副本，三个宿主能读取更新后的内容，无需重新粘贴短规则 |

回答符合预期但宿主未展示加载记录时，分别标注“行为符合”和“加载未证实”。首次手工配置与后续链接更新都需验证。

## Assumptions

- 本版采用独立的用户级可选安装，保留旧默认清单和项目安装范围。通过 Jarvis 链接使用 `plan-plain` 的既有用户会看到正文更新，即使未开启全局触发。
- 用户接受 Cursor 和 Qoder IDE 首次手工配置。短触发文本若发生变化，由用户按指引更新。宿主可能需要重新加载或新建会话。

## Risks

- Codex 用户目录可能由桌面端和其他客户端共用。排除 CLI 专项工作无法保证共享指令只对桌面会话可见。安装前明确提示影响范围。
- 统一的自然语言联动不能保证逐次执行。遇到同名 Skill 遮蔽、宿主未加载或用户规则冲突时，先核实生效来源，避免向多个目录重复安装。
- 缺失归属记录时以保留用户内容为先。卸载若保留项目，应列出路径和原因，不能报告完全清理。

## Handoff Notes

下一步按[安装说明](../../README.md)完成两个 IDE 的用户规则配置，在新会话执行行为验收。保留现有链接和业务工程配置。

实施验证后，把长期规则保留在对应 Skill，安装与使用结论写入 README，同步现有技能索引。计划已有版本历史且获准清理后，删除完成的计划文件。保留未验证项及其复测条件，不自动提交或推送。
