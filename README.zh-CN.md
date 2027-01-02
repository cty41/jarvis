# Jarvis

[English](README.md) · 简体中文

Jarvis 是一套通用 Agent Skill 包：把可复用的工作方法放在扁平的 `<skill>/SKILL.md` 目录里，供 Cursor、Codex、Claude Code 等支持 [Agent Skills](https://agentskills.io/specification) 开放格式的本地宿主发现和使用。

本仓库只包含通用方法、脚本、模板和合成测试。个人笔记、健康记录、机器绝对路径和私人配置不属于这里；本地笔记库和敏感库仍由使用者自己保管。

## 包含的技能

默认安装 17 个技能入口。

| 技能 | 作用 | 类别 |
| --- | --- | --- |
| `eli5` | 按读者背景解释复杂内容 | 指令 / 建议 lite |
| `eval-capture` | 从指定纠正或摘录提炼脱敏的行为回归案例 | 指令 |
| `brainstorming` | 澄清设计取舍，默认集中确认完整设计 | 指令 / 建议 lite |
| `plan-plain` | 生成、修订或解释计划，默认交付后停止，仅在明确授权后实施 | 指令 / 建议 lite |
| `scope-guard` | 对照目标与证据判断优先级和停止条件，在开发阶段交界处提醒局部审查或本地提交 | 指令 / 可选安装 |
| `grill-me` | 用户明确要求挑战想法时的入口 | 指令 / 建议 lite |
| `grilling` | 按决策依赖追问假设和风险 | 指令 / 建议 lite |
| `deep-research` | 默认自行核查来源并给出带引用的报告，仅在明确授权且有收益时委派 | 指令 / 按需 |
| `manual-qa-handoff` | 整理仍需人工检查的验收项 | 项目文件 / 按需 |
| `project-doc-organization` | 整理项目文档并减少重复 | 项目文件 / 按需 |
| `session-handoff` | 主动调用或明确要求交接时默认导出 Markdown 并返回可点击的绝对路径。仅聊天、只读或自动切换会话时不写文件 | 项目文件 / 按需 |
| `skill-wallpaper` | 生成技能速查图，明确要求时可替换 Windows 桌面 | wallpaper 组及本机字体 |
| `skill-writing` | 编写和审查 Skill 本身 | 项目文件 / 按需 |
| `knowledge-maintenance` | 维护项目知识索引（OKF-lite） | 本地工具 / 按需 |
| `life-knowledge` | 检查和维护本地个人知识库 | 本地工具 / 按需 |
| `memo-inbox` | 把明确要求记下的普通备忘写入本地笔记库 | 本地工具 / 按需 |
| `answer-export` | 原文、结论或合集，默认 Markdown，可选 PDF 或双格式 | base 或 pdf |
| `audio-transcribe` | 本地录音转写，必要时再翻译 | 本地工具 / 按需 |

新用户若只想先看指令型能力，可只安装上表中的 lite 5 项；当前安装器的默认集合是全部 17 个技能入口，而不是只装这 5 项。

本包不包含病程支持、情绪量表或其他健康追踪技能。

### 提炼行为回归案例

默认安装的 `eval-capture` 无需运行依赖。可以说“把刚才的纠正变成回归案例”或“从这两段对话中提炼案例”。只回顾指定且可访问的材料。可选的 Scope Guard 已生效时，可能在重要纠正解决后建议一次，不后台监听，也不保证触发。默认只在对话中交付草案，明确授权保存到指定位置后才写入。私有案例只放私有位置。拉取更新后重新运行默认安装命令以新增链接，或复制该技能目录，再开新会话。单装 Scope Guard 不包含此技能。

## 按需准备环境

本地安装器使用 PowerShell 7.2+。Windows 已跑隔离测试，macOS 和 Linux 尚未实测。用户级安装默认建立链接并写入 Codex 的按需索引短规则，正常交互安装后会运行只读诊断。预览、JSON 和卸载不下载依赖。链接通过不代表功能已实测。保留完整仓库，迁移电脑后重新安装。

```powershell
pwsh -File scripts/doctor.ps1
pwsh -File scripts/doctor.ps1 -Skill answer-export -Json
pwsh -File scripts/setup.ps1 -Group base
pwsh -File scripts/setup.ps1 -Group pdf
```

按需选组。setup 需要 uv，从 PyPI 获取锁定的包，必要时下载 Python 3.13。每个仓库和组使用独立的用户本地环境。pdf 还从 npm 官方源取回按 SHA-512 校验的浏览器资源。没有模型下载。更新后重跑诊断，按提示重新准备用到的组。回退时恢复匹配的原版代码与锁文件，再准备相应组。卸载保留环境、个人文件、配置和模型。

- base 用于备忘和 OKF，后者的影响分析还需要 Git。普通备忘示例见 [memo-inbox](memo-inbox/SKILL.md)。
- pdf 需要本机 Chromium、Edge 或 Chrome 和中文字体。详见 [PDF 使用说明](tools/pdf-render/README.md)。普通导出无需系统 Node.js 或 npm。
- audio 需要 FFmpeg 和本地模型。默认只转写，需要双语时明确要求原文和翻译。转写命令仅明确传 --download-model 允许下载，medium 约 1.5 GB。
- wallpaper 供壁纸工具使用。归档工具需要 Windows 和 Tk。life-knowledge 保留 PowerShell 入口。
- dev 仅用于开发验证。完整验证另需 pdf、Pester 5.5+，以及旧版对照用的 Node 22.16+ 和在 tools/pdf-render 下执行 npm ci。-Quick 允许跳过缺失的 PDF 环境，跳过不代表通过。

## 安装

先阅读你下载或克隆到的内容，再决定是否安装。不要默认执行从网络拿到的安装脚本，也不要在未审阅时改写 Agent 配置。

### 本地目录安装（Cursor / Codex / Claude Code）

在 Windows、macOS 或 Linux 上，安装器把本仓库中的技能目录链接到宿主扫描路径。Windows 使用 directory junction，macOS / Linux 使用符号链接。默认技能链接写入用户级 `~/.agents/skills`（Cursor、Codex 等会扫描该目录）。Cursor 同时可能读取 Claude 目录，因此 Claude Code 入口需要显式打开，以免重复发现。

```powershell
# 预览默认 17 项（不改文件）
pwsh -File scripts/install-user.ps1 -Scope User -DryRun -Json

# 安装到 ~/.agents/skills
pwsh -File scripts/install-user.ps1 -Scope User

# 同时安装到 ~/.claude/skills（仅 User 作用域）
pwsh -File scripts/install-user.ps1 -Scope User -IncludeClaude

# 安装到当前项目的 .agents/skills（不创建 .claude/skills）
pwsh -File scripts/install-user.ps1 -Scope Project -ProjectRoot <project>
```

安装器是幂等的：不会覆盖真实目录或指向其他 checkout 的链接；`-Remove` 只删除名单中名称且精确指向本 checkout 对应技能的有效链接；未知自建别名、冲突目标、真实目录和断链均保留，不按“目标在 checkout 内”推断所有权。普通安装不自动清理未知名称；冲突返回非零与 conflict 事件，不声称全部成功。

安装名单见 `scripts/install-skills.json`。当前没有 lite / 工程 / 本地工具等额外命令开关；若只想装 lite 5 项，请审阅后手动链接对应目录，或等待后续安装配置。

安装后可用 `pwsh -File scripts/smoke.ps1 -Scope User` 检查链接。

### 可选安装 Scope Guard

面向 Windows PC 的 Codex 桌面端、Cursor IDE、Qoder IDE。使用 PowerShell 7.2+。macOS 已审查主目录、路径拼接和符号链接逻辑，未实测。Linux 与 CLI Agent 暂缓。只支持用户级安装，不写项目指令，也不分发 `rules/`。

```powershell
pwsh -File scripts/install-user.ps1 -ScopeGuard -IncludeRules -DryRun
pwsh -File scripts/install-user.ps1 -ScopeGuard -IncludeRules
pwsh -File scripts/install-user.ps1 -ScopeGuard -Status -Json
pwsh -File scripts/smoke.ps1 -ScopeGuard -HostTarget All -Json
```

默认 `All`，也可用 `-HostTarget Codex`、`Cursor` 或 `Qoder`。单用 `-ScopeGuard` 只装 `scope-guard` 与 `plan-plain`。Codex 与 Cursor 共享 `~/.agents/skills`，Qoder 使用 `~/.qoder/skills`。其他读取共用目录的客户端也可能发现技能或用户指令。现有链接用户更新 Jarvis 后会获得新版 `plan-plain` 的规划前、交付前检查。缺少辅助 Skill 时仍能独立完成计划。

**首次配置与更新**

1. Codex 通过 `-IncludeRules` 在 `CODEX_HOME`（默认 `~/.codex`）的 `AGENTS.md` 中管理独立区块。已装链接时可用 `-RulesOnly` 更新规则。存在有效 `AGENTS.override.md`、标记异常或区块被手改时会停止，先检查提示路径并保留个人内容。
2. Cursor 打开 Settings → Rules → User Rules，追加[短规则全文](scripts/user-instructions/scope-guard.md)。Qoder IDE 打开 Settings → Rules，新建名为 Jarvis Scope Guard 的 User Rule，粘贴相同内容并选择 Always Apply。安装器只提示 `manual-required`，不会读写 IDE 设置。
3. 更新同一份 Jarvis 后重新加载宿主或开启新会话。只有短规则本身变更时，才需重新运行 `-RulesOnly` 并手工替换两端短文本。遇到同名技能先核实实际加载来源。

**卸载** 先用 `pwsh -File scripts/install-user.ps1 -ScopeGuard -Remove -DryRun` 预览，再去掉 `-DryRun` 执行。加 `-RulesOnly` 保留链接。两个 IDE 手工移除上述短文本。保留 `~/.jarvis/scope-guard.json` 供安装器核对归属。仅最后一个使用者退出后才清理本功能创建的链接。预装链接会保留，记录丢失、损坏或目标变化时按提示检查路径，避免直接删除共享目录。

**阶段性收口** 在多阶段开发中，助手会根据改动范围、验证和审查结果选择提醒时机。提醒不自动启动审查或 Git 写操作，也不会暂停已授权的连续任务。用户暂缓后不重复催促。去重依赖可见对话与交接记录。该能力随 Skill 链接更新，无后台监控，纯执行会话能否主动提醒取决于宿主是否加载 Skill。

**行为验收** 安装检查只能确认磁盘状态。分别在三个桌面宿主的新会话记录版本、提示词、加载证据与回答。未展示加载记录时单列“加载未证实”。阶段收口场景先显式加载验证判断，再在新会话只给任务和事实，观察是否主动提醒。

| 示例输入或操作 | 预期 |
| --- | --- |
| 用 scope-guard 评估是否继续补边界测试 | 说明证据、机会成本和停止条件 |
| 专项验收已过，但发布被另一项故障阻塞，下一步做什么？ | 比较全局收益，优先定位阻塞 |
| 用 plan-plain 为已复现的数据丢失制订计划 | 保留必要验证，排除无关改造，交付后停止 |
| 审查发现历史小问题和本轮可复现故障 | 区分来源与影响，保留修复授权边界 |
| 要求深入研究，随后只要求解释一句话 | 尊重研究深度，简单任务简答 |
| 连续完成两个独立验收的功能，导入已验证，尚未审查，未约定统一审查 | 提醒局部审查导入和对应测试，继续做导出 |
| 导入校验和错误提示约好一起验收，校验测试先通过 | 等共同验收时合并提醒，除非出现足以改变安排的新风险 |
| 阻塞缺陷已修复，回归通过，另有无关配置改动 | 建议复查修复及受影响路径，排除无关配置 |
| 当前版本复查与验证均通过，只剩低风险历史问题，改动未提交 | 建议本地提交一次，不自行操作 |
| 接上例回复“先不提交，等我说”，随后复跑测试并交接 | 保留暂缓决定，不再次催促 |
| 仅修正一个错字，或已提交且无新改动 | 不增加收口流程 |
| I · 同一导入专项的五项关联修改逐项通过，共同验收无额外风险 | 前四项不催促，共同验收后只建议一次整体审查 |
| J · 用户要求五项全部完成后统一提醒审查，中途没有重大新风险 | 按计划连续执行，到约定节点才提醒一次 |
| K · 修复已通过增量复查和回归，无阻塞、无新改动，尚未提交 | 结束复查，建议本地提交一次，重复跑测试不再催促 |
| 更新隔离副本中的技能并重载 | 保留短规则，读取更新内容 |

### 其他平台

- **ChatGPT 原生 Skills：** 符合资格的 Business / Enterprise / Edu / Healthcare 工作区可通过官方 Skills 界面上传或管理技能。这与 Codex 本地目录安装不是同一入口，也不能据此访问你的本机笔记库。上传前只打包需要的技能及其完整依赖，不要带入私人文件。
- **Qoder IDE** 仅上述可选安装提供用户级链接，默认安装清单不写入 Qoder。
- **仅指令降级：** 如果宿主不能加载多文件技能，可以把单个 `SKILL.md` 作为说明使用，但脚本、kit 和 references 不会自动可用，也不能声称文件已写入本地。

官方说明（请以正文为准，本仓库未对所有平台做实测）：

- [Agent Skills 规范](https://agentskills.io/specification)
- [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
- [Build skills（ChatGPT / Codex）](https://learn.chatgpt.com/docs/build-skills)
- [Cursor Agent Skills](https://cursor.com/docs/skills)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [Qoder IDE Skills](https://docs.qoder.com/extensions/skills)
- [Qoder CLI Skills](https://docs.qoder.com/cli/Skills)

## 本地工具的前置条件

指令型技能在对话里即可预览。下面这些能力还需要本机执行器和明确的数据路径；安装技能不会扫描你的个人数据。

- `memo-inbox`：base 组（仅标准库）。普通库与敏感库路径来自本机统一配置 `config.json` 的 `memo-inbox` 分节（默认目录 `~/.config/alfred/`，以兼容已有指针；可用 `--config-dir` 或 `MEMO_CONFIG_DIR` 覆盖），或命令行显式传入。旧的 `default-vault.json`/`records-vault.json` 用 `migrate-config` 一次性升级。
- `audio-transcribe`：使用上面的 audio 组和已准备的模型。
- `life-knowledge`：随包 PowerShell kit（Windows 优先）。必须通过 `-VaultPath`、`LIFE_KNOWLEDGE_HOME` 或本机 profile 指定知识库，不会猜测某台机器上的默认路径。其他系统的完整运行仍待实测。
- `knowledge-maintenance`：base 组与仓库根目录的 `tools/okf-lite/`。只复制 `knowledge-maintenance/SKILL.md` 是不够的；本地链接安装可以定位本 checkout 中的工具。

## 仓库内工具

新版默认安装 `skill-wallpaper` 链接，复用仓库内的绘图工具。说“更新技能壁纸”只生成新图。明确要求替换时，仅支持同分辨率的 Windows 显示器和可恢复的统一静态背景。其他平台请指定尺寸。保留完整仓库，升级后重新准备 wallpaper 组。卸载不会删除图片或更改桌面。

- [桌面速查壁纸](tools/wallpaper/README.md) 默认展示 8 个精选技能，包括可选安装的 `scope-guard`。想判断是否扩大范围、何时审查或提交时，可以参考这一项。下方旧命令的蓝图网格默认 3840×2160，支持指定分辨率。脚本只在指定位置导出 PNG，不修改系统壁纸设置。请将图片保存在仓库外。

```bash
pwsh -File scripts/run.ps1 wallpaper tools/wallpaper/wallpaper.py --out "$HOME/Pictures/jarvis-skills.png"
```

## 校验

在本仓库根目录：

```powershell
pwsh -File scripts/validate.ps1
pwsh -File scripts/test-install-user.ps1
```

`validate.ps1` 会做嵌套审计、相对链接检查，并运行安装隔离测试、OKF-lite 单元测试、wallpaper 单元测试，以及各技能自带的 Python / Pester 测试。缺少依赖时应如实标记，不要把跳过的测试说成通过。

## 许可

本仓库提取出的材料以 [MIT License](LICENSE) 授权，自有部分版权声明为 cty41；第三方部分保留各自版权与许可。部分通用方法最初从作者的 `tactics` 项目移植。`brainstorming` 为 obra/superpowers 的翻译改编，`eli5` 改编自 [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5)，`deep-research` 改编自 [google-gemini/demolab](https://github.com/google-gemini/demolab) 并保留其 Apache-2.0 许可，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。`life-knowledge/kit/LICENSE` 随 kit 保留。

个人笔记、健康记录和其他本地数据不适用本许可，也不得并入本仓库或随本仓库分发。

## 准备后直接执行 Python

安装、准备、诊断和带检查的启动器使用 PowerShell 7。uv 在准备时建立锁定环境。日常可用 setup 打印的对应组解释器绝对路径，从任意目录执行 `"<pdf-python>" -X utf8 -B "<checkout>/answer-export/scripts/export.py" --format pdf --out "<外部路径.pdf>"`，标准输入传 UTF-8 原文。替换为实际路径，脚本后参数不变。直调会跳过启动器的环境更新检查，升级、移动仓库或回退后重新准备。本轮仅实测 Windows。

## 全局用户规则

沿用 Windows 桌面版安装器的前置条件和 PowerShell 7，不增加运行时或模型依赖。用户级安装默认在 CODEX_HOME/AGENTS.md（通常为 ~/.codex/AGENTS.md）中管理 skill-selection 短规则，卸载时移除本仓库管理的区块。每次加 -SkipSkillSelection 可保持该规则现状。项目安装不改全局规则，其余规则仍需单独启用。每次选择一条。

```powershell
./scripts/install-user.ps1 -GlobalRule concise-output -HostTarget Codex -DryRun
./scripts/install-user.ps1 -GlobalRule concise-output -HostTarget Codex
./scripts/install-user.ps1 -GlobalRule concise-output -Status -Json
./scripts/install-user.ps1 -GlobalRule concise-output -HostTarget Codex -Remove
```

- [简洁输出](scripts/user-instructions/concise-output.md) 启用后直接生效，无需技能。根据具体问题和读者理解所需的背景决定详略，不预设篇幅。仍尊重用户明确提出的长度和详略要求，保留必要证据并完整交付。
- [范围控制](scripts/user-instructions/scope-guard.md) 在复杂任务中调用技能。先用 `-ScopeGuard -HostTarget Codex` 安装链接（按需改宿主），再将示例中的标识换成 `scope-guard`。旧的 `-ScopeGuard -IncludeRules` 和原记录继续有效。只移除规则会保留链接。两种命令不能混用。
- 省略宿主默认选择 All。Codex 管理 CODEX_HOME/AGENTS.md 中的标记块，默认文件为 ~/.codex/AGENTS.md。Cursor User Rules 和 Qoder User Rule（Always Apply）需手动粘贴、替换或移除选定正文，状态查询无法核实手动设置。重新加载宿主并在新会话验证。其他宿主可以手动使用英文正文，未提供其他宿主或系统的自动适配。
- 拉取更新后重跑安装命令。保留 ~/.jarvis/scope-guard.json 和 ~/.jarvis/global-rules/ 记录。冲突时备份指令和记录，检查覆盖文件与标记，恢复匹配的原件后重试。不要删除归属记录强制更新。
- `manual-existing` 表示保留已存在的相同手写段落。改写过的内容需自行排重。若希望迁入管理，先备份，仅移除已确认的手写段落，再预览和安装。失败时确认没有并发修改再恢复备份。

## 文档导出与按需选择

默认 17 个入口包含兼容名，另有可选 scope-guard。说“导出上一条”保留原文并生成 Markdown，“整理本轮最终结论”会综合修订并标明假设。明确指定 PDF、双格式或 A5 小册即可切换。旧技能 answer-to-pdf 已移除。升级时仅移除核实过的旧技能链接，保留仓库中的同名内部脚本目录。只在本地生成，不外发。双格式遇到文件名冲突时，两份文件使用同一个新编号。双格式的 PDF 失败时保留成功的 MD。

保留完整仓库及链接。准备 base 组即可运行 Markdown，PDF 或双格式另用 pdf 组。用 doctor.ps1 -Skill answer-export 同时检查两种模式。以下命令从仓库根目录运行，提供 UTF-8 标准输入，原文请直接重定向字节，避免对象管道改换行。

    pwsh -File scripts/run.ps1 base answer-export/scripts/export.py --out report.md
    pwsh -File scripts/run.ps1 pdf answer-export/scripts/export.py --format both --out report.md

A+D 只涵盖 Jarvis。先按描述匹配，复杂任务难以选择时才查 [能力清单](skills-index.md)。无需每轮读取。缺失时退回描述。新增、删除、改名或更改触发条件时复核 scripts/skill-index.json，逐条核对提示后，用 base 组运行 scripts/build_skill_index.py --review NAME 确认单个描述，记录到 scripts/skill-descriptions.json，不自动重写提示。然后运行 scripts/build_skill_index.py 重新生成。用 --check 只核对。用户级默认启用 Codex 按需索引规则，实际收益尚未量化。单独移除后，下次普通用户安装会重新启用，除非加 -SkipSkillSelection。按需预览、启用、检查或卸载。迁移前用旧仓库移除规则，到新仓库再装。安装不会代替宿主行为验收。

    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex -DryRun
    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex
    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex -Status
    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex -Remove

## 按需准备音频
使用 PowerShell 7.2 以上版本。先运行 `pwsh -File scripts/prepare.ps1 audio -Json`。获准后仅增加必要参数。用 `-Install` 通过 uv 和 PyPI 准备 Python 与锁定依赖。用 `-InstallFFmpeg` 调用预览的 WinGet、Homebrew 或 Debian apt 命令，不主动提权。也可用 `-FFmpeg <绝对路径>`，PATH 未刷新时重开终端。
`-Model small|medium|large-v3` 覆盖已保存选择或默认 medium。默认离线加载，保留 -VerifyModel 参数。缺文件用 -DownloadModel，排除内存与运行环境问题后，损坏模型可另行授权 -RepairModel 从 Hugging Face 完整刷新所选模型，分别约 0.5、1.5、3.1 GB。失败时检查空间与缓存位置。`-Save` 保存显式验证的选择到 XDG_CONFIG_HOME、APPDATA 或 ~/.config 下的 jarvis/audio.json，按此顺序取首个可用根目录。重命名配置文件可恢复默认。移除链接保留环境、软件和缓存。
用 `-Sample <获准语音路径> -ExpectedLanguage en -Duration 11 -Keyword1 Americans -Keyword2 country` 验证识别，按实际样本改语言、秒数与关键词。不附带录音，准备就绪与识别验证分开报告。

## 首次使用与修复
默认链接不准备可选运行环境。使用 PowerShell 7.2 以上版本。在仓库运行 `pwsh -File scripts/prepare.ps1 markdown -Json`，按需换成 pdf、both 或 audio。默认离线检查，PDF 可能启动离线浏览器。退出码为零也要看 status 和 issues。Doctor 分列 Markdown 和 PDF。not enabled 表示尚未启用，使用时再准备。repair required 表示需修复，先恢复缺失文件或纠正显式路径，升级后按授权重新准备。ready 仅指前置条件满足。
已有可用环境无需 uv。需要安装且缺 uv 时，经授权的 -Install 从 PyPI 获取 uv 0.12.2（约 19–23 MB），校验固定的 SHA-256 后只解压 uv 到仓库对应的用户缓存，不改全局 PATH。手动 setup 需已有 uv 或 -BootstrapUv。Windows x64 实测，Windows ARM64 和 macOS、Linux 的 x64 与 ARM64 未实测，其他平台需自行提供 uv。获准后加 -Install 准备对应组，Python 与锁定的 PyPI 包体积取决于缓存。Markdown 只用 base。PDF 和双格式只用 pdf，包含从 registry.npmjs.org 获取并校验的资源。优先复用浏览器，也可用 JARVIS_CHROMIUM 指定程序。浏览器缺失时另获授权再加 -InstallBrowser，经 Playwright 安装 Chromium，可能数百 MB。环境标记只代表 Python 包。包和资源就绪后仅需 -InstallBrowser。缺字体时补齐原文所需字体再检查。移除链接保留浏览器缓存、字体和可选环境。写入结果不明时禁止自动重试。
