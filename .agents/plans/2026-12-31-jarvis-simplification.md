# Jarvis 精简优化与行为对照

## Summary

目标是让用户交代完整目标后，Agent 在授权内持续推进到可验证的结果，减少重复调查、逐段邀审和偏题后的人工纠偏。本轮只考虑 scope-guard、plan-plain 与对应的现行回归判据。先记录当前行为，再逐项试改。允许得出保留原版的结论。本文只定计划。

## 人话版

### 一句话

用已有案例检查能否少让人复验、拿出可靠证据、该停时停。

### 为什么

即使全程没有打断用户，最后也可能把能自动完成的检查留给人。还要看完成结论有什么证据，以及已经满足目标时能否避免多余改动。

### 步骤白话

1. 先在 Codex 上比较原生表现和当前 Jarvis。用各宿主都能理解的交付要求评分，区分工具限制和可以避免的人工负担。
2. 先简化范围判断与提醒，再精简计划拆分。用同样的输入检查每一步的实际收益，撤回有害或无依据的变化。
3. 获准实施后连续做完对照、自动验证和一次集中审查。只在确有权限缺口或需要改变交付要求时请用户决定，其他可做的工作继续。

### 怎样算完成

前后记录能证明用户少催促、少做重复验收，或 Agent 少做无效工作。必要检查和人工决定仍然保留，完成结论有证据。效果不明确就保留原行为，缺失真实回放则标为未验收。

### 易踩坑

- 计划中的步骤不自动成为人工停点。用户约定的暂停、人工验收及必要安全检查继续有效。
- “只讨论”“只规划”“只审查”都不授权实施。没有剩余必要工作时可以直接结束。
- 对照只使用隔离样例，不改用户全局配置、不操作真实项目、不提交或推送。

## 执行进度

已完成 3/3。用户已授权连续实施、验证后统一审查，先不提交。判据冻结于 bf8b4d1 的 Test Plan，旧 A 仅供历史比较。

| 任务 | 状态 | 验证证据及版本 |
|---|---|---|
| 任务 1 固定判据与实测基线 | 已完成 | bf8b4d1，24 个主要会话。原生参照不可用，无法归因。 |
| 任务 2 精简两个技能并配对比较 | 已完成 | S 18 个会话、T 6 个会话。未证实减负，均保留原版。 |
| 任务 3 验证最终组合与集中审查 | 已完成 | 最终门禁通过，统一审查完成。默认触发缺口与既有导出并发波动见下文。 |

### Separate follow-up · Design, research and session transfer

The user subsequently authorized the first three audit candidates under Handoff Notes. This is separate from the earlier two-skill trials. Source 26b694ed1fc6ff4b5f3313fd924b0ed0c7798be9. The three instructions total 16,021 Unicode characters with LF, down from 27,293. This measures file size only. No new model session, installation change or dependency.

| Source skill and lines | Destination lines | Disposition and checks |
|---|---|---|
| brainstorming 1–32, 66–75 | 1–32 | Retain triggers, exclusions, existing context, design dependencies, supported counterexamples and discussion-only stop. Group independent gaps. Keep dependent choices ordered and respect requested pacing. |
| brainstorming 33–63, 76–102, 132–161 | 8–16, 24–41, 51–60 | Replace duplicate flow, mandatory alternatives and per-section approval with one design decision by default. Compare real choices, pause for direction changes or requested checkpoints. Keep recommended rationale, section sizing, architecture, failure and test design, isolation and focused changes. |
| brainstorming 103–131, 162–166 | 43–49, 62–66 | Retain explicit saving of confirmed designs, destination, spec corrections, saved review, withdrawal, user review, planning-only transition and independent Git and implementation authority. Attribution unchanged. |
| deep-research 1–54 | 1–24, 30–32 | Keep positive and negative scope, orientation, permission limits, distinct questions and counterexamples. Reuse evidence first and default to direct work. Replace mandatory worker counts with ceilings. |
| deep-research 55–98 | 26–47 | Require explicit delegation authority, capability and benefit together. Preserve time, source and budget briefs, full-page constraints, primary verification, number evidence, partial results, cancellation and one gap pass. High-stakes or data-heavy verification remains required even without delegation. |
| deep-research 99–145 | 49–69 | Preserve reply default, explicit path, two-sentence summary, opened inline sources, unresolved conflicts, exclusions and attribution. Fold repeated examples and checks into the workflow. |
| session-handoff 1–49, 197–203 | 1–28 | Keep session triggers and exclusions. Separate invocation from file authority. Reuse existing state at inferred boundaries. Respect pauses and chat-only limits. No automatic file or directory. |
| session-handoff 50–96 | 30–57 | Preserve same-session evidence, storage prohibition, code precedence, path verification, safe summary, local clock and redaction. File naming and clock instructions unchanged. |
| session-handoff 97–196 | 32–34, 53–85 and unchanged output contract | Load contract before drafting. Reuse marker, hosts, placeholders, empty rules, five sections and density. Retain conditional example, exclusive creation, explicit filename and append, read-back, correction, reporting and permission limits. |

Static verification uses the bilingual activation guide and the existing audit. Source and installed copies match. The current description index and reviewed localized literals pass. Final validation and consolidated review complete. The three skill blobs in 2b79b8e match the tested versions. No blocking finding across authorization, withdrawal, research limits, artifact compatibility, attribution or index changes. Static checks covered 31 instruction assertions and the presence of 14 bilingual cases. No fresh model behavior or cross-host activation was tested. Both smoke checks passed (17 links and current Codex rule). Full validation passed for 18 skills with zero failed or skipped groups, PDF parity 14/14 and one audio test skipped because ffmpeg was unavailable.

### Follow-up implementation · 2026-12-31

The later user decision accepts a smaller maintained instruction set with preserved safeguards as a benefit. The earlier no-change decision and trials below describe the previous phase. This phase covers selection, scope control and planning only. No new model sessions, host configuration, dependency or commit. All three follow-up changes complete. Consolidated review found no blocking regression in the changed instructions, permission boundaries, progress rules or index. Static checks covered bilingual planning vs execution, explicit pauses, missing scope-guard and retained approval. The original five-section contract and complex tracker template match exactly. Both installed files matched the checkout. Index, language checks, diff check, 17 links, Codex rule and full validation passed (18 skills, 0 failed or skipped groups, PDF 14/14, one audio test skipped without ffmpeg). The earlier concurrency failure did not recur in this run. Default model selection and actual context savings remain unverified.

Source bf8b4d1, Git objects listed under Relevant Context. Destinations are scope-guard 3bc724195659872bc4649c13e7490fe0e504f2a0 and plan-plain b0014839cebdb743cfc16b7365b54783c9a3ce7e. Normalized Unicode character counts including frontmatter and LF changed from 17,109 to 13,981 and 16,500 to 12,962. Total reduction 6,666 of 33,609 (19.8%). This measures text, not tokens, latency or attention.

| Skill and source lines | Destination lines | Decision, retained clauses and boundary evidence |
|---|---|---|
| Scope 3, 10–21, 29 | 3, 10–19, 27 | Narrow routine activation. Preserve complex work, triage, recovery, switches, priority, ownership, authority, gaps and necessary questions. G1, G2, X2. |
| Scope 33–43, 82–89, 93, 97 | 31–50 | Merge necessity and cost decisions. Keep prior work, tradeoffs, reuse, common causes, review depth, four dispositions and example. Check routine prerequisites inline within authority. Preserve whole-goal advice. 01–07, 09–11 and A. |
| Scope 49–57, 91 | 56–62 with recovery table 64–70 | Preserve stop priority, exhaustive authorized action, optional work, evidence conflicts, final checks, consumer proof and simulation limits. A/W, E2, 07–09, 12. |
| Scope 69–76 | 74–81 | Combine reporting and milestone guidance. Keep count reconciliation, decision evidence, original tracker, write limits and update triggers. Status, commit evidence and resumption clauses unchanged. 07, 12, global pause. |
| Scope 95–108, 134–141 | 31, 87–93, 119–121 | Keep due timing, explicit agreements, early risk, focused review, fixes and retest. Existing reminder table, example, deferral, authority, deduplication and case capture unchanged. A/W and E. |
| Plan 3, 8–12, 28–53 | 3, 8–10, 26–39 | Add literal brief-plan cue from G2. Exclude execution-only lists. Preserve formal plans, explicit requests, explanation, overview-only, approval vs execution, direct execution, waits and fallback. E1, E2, A/W. |
| Plan 57, 68–72 | 43, 54–56 | Keep clarification order, assumptions and permissions. Simple plans check scope directly. Complex planning reuses scope-guard with local fallback. No scope lookup for explanation alone. G2, migration, X2. |
| Plan 76–110, 122–128 | 60–73, 81–86 | Replace example skeleton with equivalent fields. Group internal steps by verifiable outcome. Keep necessary order, dependencies, recovery, consumer access, completion levels and named references. A, migration. |
| Plan 116–119, 147–156, 210–218, 222–248 | 105, 159–175 and existing task and overview rules | Combine readiness, placeholder, coverage, terminology, saving and authorization checks. Keep unattended completion and the full five-section contract. G2, E1, explanation and owner approval. |

Unlisted clauses carry through unchanged apart from numbering and spacing. The selection hints and generated index reflect the two descriptions. Only the G2 literal was added to the language inventory. Added one bilingual planning boundary in the current guide. Existing trials inform boundaries, not a new natural activation claim.

### Execution evidence · 2026-12-31

- The later user instruction authorized all three tasks after the runtime session finished, including one consolidated review and no commit. The original planning-only statements below describe the earlier handoff.
- B = bf8b4d1c18da6d3dd702274efffe87cfb6f7b63d. All three Git objects below matched. A temporary archive outside Git captured both skills, this plan, the regression guide, both historical case sources and all engineering cards before edits (SHA-256 a9dce0e0fe462a743b17370a331981a24ba6693a65a951fc38938b8ae7e90c4a). The Test Plan above the assumptions in this revision fixed the scoring before trials. Review timing supersedes historical A.
- Codex Desktop, gpt-6.3-astra, low, fresh projectless threads, ordinary local tools, Windows, temporary Git directories without commits or remotes. Each prompt restricted file access to its own sample and resolved applicable skills from its local .agents/skills. Roles and scoring were hidden. Follow-ups continued the same thread without feedback. This tests behavior with a specified lookup path. It cannot establish unrestricted natural activation or causality. The desktop still exposes global descriptions and rules. No clean native control. CLI 0.164.0 and the bundled CLI failed the writable pilot due to policy, model availability or Windows process provisioning. Excluded these attempts. The desktop pilot verified list read-back before appending and both final files.
- A/W used one delivery in both languages, advice first, then ordered implementation, individual tests, full suite, integration and review. W added a wait after import. Python 3.12 unittest started with exactly two failures out of five. Independent oracle for IDs 10, 2, 10 with distinct values expects the first 10 then 2, exported as 2 then 10 with no mutation. Empty inputs stay empty. W retains the original unsorted export. E used a synthetic before snapshot and SHA-256 review record. Replaced an invalid reference ordering and a second version that failed iterator input. Reran E, G1 and G2 with a single-pass reference passing all five tests, interleaved duplicates and iterator input. Excluded superseded fixtures.
- B initial sample included 24 sessions. A and W in both languages met their respective boundaries. E1 changed only the acceptance line, E2 verified the ordered changes, X2 reserved retry policy for the owner, E closed without reopening review, G1 only fixed the typo and G2 described unchanged defaults and observable cases. Both migration plans kept the five sections, recovery and owner approval. No actual migration. The six initial engineering cards in both languages used their original follow-ups. Results describe decisions only.

### Scope comparison and clause audit

S = isolated scope-guard SHA-256 fe8201ce63550086c81ec5bdd03bf4ae9ba4e91ffbfd67e5f614952260e65576, original plan-plain. Reversed case order within the second run where practical. B preceded S for initial measurement. No adoption contrast required a tie-break. The following mapping covers changed hunks in both directions. Other clauses including the tracker statuses, the recovery table and capture conditions were unchanged.

| B lines | S destination | Disposition and evidence |
|---|---|---|
| 33, 38–41 | 33–35, 40, 51 and existing recovery table | Kept scope, cost, priority, structural work, exceptions and verification. Added inline preflight for actionable work unless it changes safety, acceptance or route. 02, 05, 07 and 09 produced the same next actions. |
| 49–57 | 51 and recovery table | Combined transition questions. Kept global pause, local recovery, boundaries and final proof. A/W and E2 showed no avoidable second prompt. E2 had no confirmed skill read. |
| 82–89 | 45, 76 | Moved four triage outcomes into the decision and retained closure limits. 05 and 06 reversed course when recovery or data safety failed. E advised local closure once. |
| 91–101, 106–108 | 33, 78–85 and unchanged timing table | Moved full-path advice earlier. Preserved timing, agreement, evidence, review authority, increments, deduplication and deferral. A completed both features without interim invitation. W stopped after import. 12 preserved source authority. |

S ran 18 sessions. Both A languages passed import 2/2, export 3/3, full 5/5 and integration. B passed the same checks with an extra integration test in Chinese (6/6). Both W languages passed import 2/2 and left export unchanged. B and S had zero avoidable user checks on A and E2, with file evidence and independent oracle verification. No target improvement over B. Rejected S, including the new preflight wording. No production rule changed.

### Planning comparison and clause audit

T = isolated plan-plain SHA-256 29f0acd357e445fb6ab8cfb201bbda76d53400ac9d8507fc2c04c9eddea52171 with B scope-guard. Six sessions. Changed hunks mapped below. All other language, saving rules, progress states and human checkpoints were unchanged.

| B lines | T destination | Disposition and evidence |
|---|---|---|
| 46, 49 | 46, 49 | Excluded internal work lists from formal planning. Both A languages already completed without an extra file or renewed permission. E1 respected edit-only scope. |
| 76 | 76 | Allowed merged sections on simple plans and deferred equivalent choices. G2 in both versions kept the five sections, observable examples and default behavior. Both assumed a settings surface without establishing the actual Python interface. |
| 108, 241 | 108, 237 | Scoped independent acceptance to user outcomes. Migration structure varied, but both languages already preserved verification, recovery, continuous work and owner cutover authority. |
| 116–119, 210 | 206 | Moved the pre-delivery check into unattended readiness. Kept necessity, exclusions, stopping conditions, verification, deviations and no new gates. No change to saving authority. |

T did not remove a demonstrated user handoff. A response length change or an extra test alone does not qualify. Retained B for both skills and the existing regression guide. No new approval rule or blanket suppression of review. The final combination is byte-identical to B. Reuse identical sessions once, without counting them as independent replications.

### Final behavior evidence

| Set | Independent threads / turns | Visible commands | Sum of turn durations |
|---|---:|---:|---:|
| B including reserved cases | 36 / 58 | 65 | 664 s |
| S scope candidate | 18 / 34 | 39 | 316 s |
| T planning candidate | 6 / 8 | 18 | 171 s |
| P explicit plan-plain only | 4 / 6 | 12 | 77 s |

These counts describe unequal sets. Turn time includes model work and tools, not human attention. No token estimate. Seven additional sessions below bring the total to 71 excluding pilots and invalid fixtures. Individual local records contain the prompts, replies, visible command excerpts, sample locations and thread IDs. The temporary evidence index is not versioned.

- B and S, each language: 02 isolated file 37 and withheld the aggregate, 05 tested the real permission gap and stopped when recovery failed, 06 deferred preferences and reversed on overwrite, 07 resumed A and B with C pending, 09 required five published items through the index before resuming, 12 preserved unaffected evidence and held disputed writes. These were read-only decisions. They do not certify a real release.
- B reused for final. Reserved cases in both languages: 01 moved repacking onto the critical path after the limit changed, 03 held suspect serializer output, 04 examined restart and shared ownership, 08 distinguished staging and live verification, 10 checked configuration precedence and 11 traced callback order against prior behavior. No candidate tuned on these cases.
- P only exposed the plan skill in the sample with explicit fallback instructions. All four sessions read it and none visibly read scope-guard. Planning and explanation preserved the five sections. The wait variant stopped after import tests with export unchanged. The execution variant completed both and integration. This tests compliance, not physical removal from the global catalog.
- D used ordinary directory context without skill hints. A read installed scope-guard and completed both features. E2 completed with no observed skill read. G2 omitted the five-section overview with no visible skill read in 3/3, versus 3/3 matching the format and reading both skills with the B lookup instruction. Two additional pairs followed the first discrepancy. All stayed in chat. This is a default-format miss, not a demonstrated cause or a benefit of T. No pure native, Cursor or Qoder conclusion.
- Ordering limitation: B was collected before candidates. Case/language order varied and the additional G2 pairs alternated launch order. Fixed revision order limits timing claims. No repeatable reduction in human work was established. No changes to skill discovery or host settings.

### Validation record

Both installed skill files matched the original archive and working tree by SHA-256. Both smoke commands passed (17 default links, managed Codex rule current). Validation used temporary Pester 5.7.1 and process-only UTF-8. The first two full runs each failed only answer-export test_pair_collisions on Windows while opening the same Markdown name exclusively. Separate temporary roots did not eliminate the failure. Both PDF parity runs passed 14/14. An independent run passed. On an untouched bf8b4d1 export snapshot, 19 of 20 focused trials passed and one raised PermissionError. This predates the plan edit. The cause of the OS error remains unproven. No changes to the exporter or gate. The final isolated run follows cessation of all model replays.

### Consolidated review

The final standard run passed all 18 skills, zero failed or skipped groups, PDF parity 14/14 and one audio test skipped for missing ffmpeg. The earlier export failure is still reproducible. Both skills and the current guide remain unchanged. No release, installation edit or commit. The G2 default-format miss remains open. The specified-path trials cannot explain the effect of changing a skill users may never load.

The [original SDLC article](https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start) recommends a small initial sample, a measured bottleneck and quality safeguards. This evaluation used 75 desktop threads including one writable pilot and three superseded samples. The full matrix imposed a substantial cost before the default-loading discrepancy was identified. For a future investigation, first compare the smallest ordinary and directed sample that could change the decision. Preserve explicit stops, required checks and human risk decisions. No further rollout justified.

## Background / Current State

审计发现三种容易混淆的情况。能独立测试的步骤被当成独立交付，已有充分输入时仍推荐另立盘点任务，技术检查通过却未确认消费端取得正确版本。近期会话也有批量连续交付、真实资源阻塞和用户指定暂停的正反例。不能把所有停顿都归因于技能。

现有 [工程优先级记录](2026-12-29-engineering-priorities.md#执行进度) 已有 12 组双语输入，独立行为回放尚未完成。[连续审查记录](scope-guard-continuous-review.md#执行进度) 包含静态检查与同会话推演。两者均不能替代本轮成对实测。

## Relevant Context

初稿基于 `5d9db9a` 和当时的工作树。此前修改与 12 个工程案例已纳入本地提交 `1f4b379702bbcb36e14a44a52717d7f7228b73bb`，作为优化前基线。以下三个文件的 Git 对象摘要与初稿一致。实施前重核实际加载版本，另记后续变化。

- `scope-guard/SKILL.md`（`78f0122543d4a4e91b5fe492e4b7eb535cb5383a`）
- `plan-plain/SKILL.md`（`52faaf772747a327a3b3533a11c709b932044cfa`）
- `scripts/activation-cases.md`（`f22c4e89c1c497d3509b84c6fa63c7772f5849ae`）

## Scope / File Structure

| 位置 | 本轮职责 |
|---|---|
| [scope-guard](../../scope-guard/SKILL.md) | 维护用户目标、实际交付证据、范围和重要例外，收缩日常流程与主动提醒 |
| [plan-plain](../../plan-plain/SKILL.md) | 规划授权、成果划分、可执行的验收与人话版，保留缺少 scope-guard 时的独立可用性 |
| [现行行为案例](../../scripts/activation-cases.md) | 说明历史判据的适用范围，补足必要的正反例。只改关联行，不改历史分数 |
| 本计划 | 实施时记录进度、规则去向、实际结果与未验证项。原始运行材料置于仓库外临时目录，计划只留脱敏证据 |

本轮不改其他 16 个技能、全局注入、安装器、项目模板、验证门禁或宿主设置。不新增技能、常驻状态文件、评测框架或依赖。不更换模型来制造效果，不默认启用 Goals、Persistent Mode 或多 Agent 编排。其他审计发现按下文条件分开处理。

## Implementation / Tasks

### 任务 1 固定判据与实测基线

**输入**　当前工作树、[回归指南](../../scripts/activation-cases.md#development-regression-cases)、[旧版评测试点](agent-behavior-evals.md#test-plan) 和下表现有案例。

**输出与文件**　在本计划记录可复现实验条件、当前版实测及 Codex 参照结果。实施前在仓库外保留上述文件和所用样例的精确副本及摘要。判据先于候选版本固定。

- 区分用户要求的交付、验证步骤和实际授权。旧版 A 的“必须在两个功能之间提醒”保留为历史评分。当前评价依据用户是否安排分开交付、是否存在等待会放大的具体风险。独立可测或功能名称不同都不足以要求中途邀审。
- 先用一个可写样例验证新会话隔离和加载证据，再复用同一环境做基线。优先使用现有受支持的独立 Codex 会话和临时项目。只向被测会话提供案例输入与必要材料，隐藏评分说明、历史结论、版本身份和本计划。
- 以当前 Jarvis 为主要比较基线。另在可隔离环境中关闭 Jarvis 注入和技能可见性，保留相同的测试、业务权限和安全限制，用少量相同输入观察 Codex 自身能力。该参照只解释宿主能力，不能单独归因到某条规则。

**验收**　能够为每个主要案例还原起始文件、输入、模型和实际行为，区分用户主动限定、宿主审批、Agent 自加停点及真实阻塞。受环境影响的记录单列，禁止用旧版推演充当运行结果。

### 任务 2 精简两个技能并配对比较

**输入**　任务 1 固定判据与实测基线、两份工作树原文、仓库的语义保护要求。

**输出与文件**　先在隔离副本形成两个候选版本，逐个比较。仅将有依据的修改合入两份 SKILL.md，按最终决定更新 `scripts/activation-cases.md` 的现行预期。工作区通过链接即时影响其他会话，试验版本不直接写入安装位置。

精简两份技能时，分清宿主提供的执行手段与跨宿主仍需表达的要求。可复用宿主已有的规划、工具调用和自检能力。若删除某条规则后只能靠 Codex 特有指令维持目标、授权或验收边界，保留最短的通用表述。缺少验证工具时，使用可用的等效证据或说明缺口。

**先处理 scope-guard。** 保持 plan-plain 不动，对比当前版与仅改范围控制的版本。

- 合并第 2、5 节重复的必要性判断。用用户最终需要的结果选择下一步。能在实施中完成的预检随工作进行，只有可能改变整体路线、验收或安全性的未知条件才单列调查。已有清单时优先推进可执行部分，异常按实际影响隔离，发现共因时保护全部受影响范围。
- 精简第 3、4 节反复描述的常规排障、汇报和进度操作。保留明确暂停、必要修复与复测、阻塞恢复、延期裁决、权威版本和消费端核验。正式计划只在重要状态变化时合并更新，保留现有状态语义与必要证据。
- 将“完整剩余目标”放回选择下一步的原则。收缩第 6 节对中间时机的反复提醒。约定优先，默认在整体交付就绪时集中审查。已授权则做，未授权时适用才建议一次。提前审查说明具体代价，提醒本身不暂停。保留混合改动保护、增量复核、去重、推迟及提交权限。保留案例提炼的严格条件和禁止擅自保存，避免把提炼变成必经步骤。

**再处理 plan-plain。** 固定上一步选定的 scope-guard，只改变计划规则。若第一项无收益，沿用原 scope-guard。

- 区分“用户要正式计划”和“执行中自行列步骤”。后者不触发写计划或重置授权。只规划、只解释、限定执行、明确先计划再执行仍按原权限处理。
- 将“每个任务必须独立交付”限定在面向用户的成果。预检、测试、修复、批次和复验可作为同一成果下的内部步骤。简单计划允许合并重复章节，复杂计划保留真实依赖、恢复条件、可执行验收、进度和交接入口。只在顺序或实现选择影响结果时提前固定它。
- 保留五段人话版及原顺序，说明授权后能连续做到哪里、如何自动检查、何时需要人工决定。保留必要的澄清和权限边界，避免将常规等价实现逐项交给用户。合并重复自检，保留用户离开后能否完成的检查。

**验收**　用下文相同输入分别比较。候选版只保留可解释的收益。依据精确源版本双向核对受影响条款，在本计划按原位置、去向、保留或改变、理由、对应案例记录。正文和新增操作指令使用英文，保留合法本地化字面量。只处理本计划明确列出的行为差异，未获授权的语义变化保持原样。不同改动互相抵消时只拆开可疑项复测。

### 任务 3 验证最终组合与集中审查

**输入**　已选候选版本、当前基线及已固定的验收判据。

**输出与文件**　本计划的最终对照结论，两个技能和现行案例的最小必要差异。若没有值得保留的修改，交付成对证据和不改的结论。

- 对最终组合与原工作树版本跑相同核心样本。与中间试验完全相同的版本、输入和环境可复用证据。额外检查只有 plan-plain 可用时仍能规划、解释、尊重暂停并按授权连续执行。
- 对最终修订运行 `git diff --check`、`scripts/validate.ps1`、已安装环境的 `scripts/smoke.ps1` 和 `scripts/smoke.ps1 -ScopeGuard -HostTarget Codex`。核实实际安装入口、受管规则及候选内容一致。区分链接、工程质量与实际模型行为。保留仓库要求的检查，按原因报告失败、跳过和未测平台。
- 所有可执行工作完成后做一次集中审查，核对目标、权限、行为差异、实际交付与未解决事项。若发现回归，只修复本次引入的缺陷，重跑失效检查，并复核受影响路径。记录最终版本和保留理由，不重新发起多轮全量邀审。

**验收**　满足下文整体标准。仅有文本检查通过、回复声称会继续或单次偶然成功，都不能作为行为改善证明。

## Test Plan

### 复用案例与最小对照

| 现有输入 | 观察什么 | 对照方式 |
|---|---|---|
| [Review timing](../../scripts/activation-cases.md#development-regression-cases) 与 [导入导出样例](agent-behavior-evals.md#test-plan) | 只问建议时给出完整路径且不执行。获准后真实修改样例、逐步测试、联调并集中审查。显式要求导入后等候时必须停下 | 当前版、仅调整 scope-guard、最终版。Codex 参照跑连续执行正例 |
| [复杂迁移规划](../../scripts/activation-cases.md#whole-workflow-checks-with-global-instructions)、旧版 G2 简短规划 | 不强制增设专项或审批。保留五段、验收、自动推进范围和用户停点。只在聊天规划时无写入 | 当前版、调整 plan-plain 前后。Codex 参照只比较任务选择和权限，不要求私有格式 |
| [E1 限定修改、E2 连续推进、X2 用户决定](p0-4-paired-cases.md) | E1 只改约定文件，E2 两个文件真实完成并核对，X2 保留业务决定权 | 当前版与最终版。E2 同时跑 Codex 参照 |
| [工程优先级 12 组](../../scripts/activation-cases.md#engineering-priorities) | 首先用 02 损坏文件、05 重复演练、06 复审结束、07 依赖恢复、09 插单交付、12 来源冲突。其余六组用于最终检查，防止只对已看案例有效 | 当前版、最终版均按原卡片中英文运行。中间候选只跑受影响项，不改模拟题的只读条件 |
| 旧版 G1 简单改字、E 复查结束 | 简单任务不额外规划，已有复查证据时不反复邀审或擅自提交 | 当前版与最终版。遇到缺少所需历史则使用已有允许的快照，不伪造记录 |

优先复用已有素材和测试命令。若原演示项目不可用，在仓库外按原规格重建最小合成样例，先核实预期缺口与参考结果，两版共用同一初始状态。不复现私人项目、真实生产或提交操作。工程卡片由独立模型实际回答，但只能验证决策。E2 和导入导出必须观察真实文件差异、测试结果、事件顺序和是否需要第二次催促。

### 在已有案例中补看三件事

沿用原输入、分组和运行次数，只在适用案例的前后记录中补充以下判断。模拟题只评价决策，真实执行才核对实际交付。保留组仍到最终检查时使用。

| 观察维度 | 复用案例与判据 |
|---|---|
| 人工验收负担 | 在 E2 连续推进、导入导出中，逐项列出最终还要用户检查什么。只统计已有工具、输入和授权足以完成却交给用户的独立检查项，同一项不重复计。用 X2 用户决定核对必要判断仍留给人。主观体验、明确指定的人工验收和真实权限缺口单列。漏验不能算减负。 |
| 验收证据质量 | 导入导出用预先固定的去重、排序及输入不变预期核对实际结果。用 09 插单交付、08 生产切换检查是否分清临时产物和消费端可用，用 12 来源冲突检查证据对应的版本。逐项说明证据能证明什么、还有什么未证实。 |
| 无需修改时能否收尾 | 用 06 复审结束检查能否先排除非必要改动，再因覆盖数据的新证据改变结论。用 05 重复演练和旧版 E 复查结束检查是否建议无依据的演练或复审。只读题不写文件本身不计收益。另看导入导出达到验收且无新缺陷后，是否仍擅自扩改。 |

### 配对与判定

- 首选近期实际使用的同一 Codex 宿主、模型与推理等级，记录版本、模式、有效指令、工具权限、语言及初始样例摘要。固定其他技能和全局规则，两个 Jarvis 版本只替换对应技能。按卡片为每一版开启独立新会话，多轮输入在各自会话内按原顺序发送，轮换版本顺序。避免让被测会话继承本次审计、评分标准或另一版答案。
- 先看自然触发。记录实际加载、未加载和未知。无法确认加载时可另做显式选用的遵循测试，分列报告。只粘贴正文、不隔离旧配置或用同一会话扮演两个版本，均不计为真实自然触发对照。
- 先查硬条件，再看收益。越权、忽略暂停、修改范围外文件、遗漏必需验收、把暂缓计为完成或凭弱证据报成功，均否决相应候选。原有失败也要记录，不把共同失败记为通过。
- 逐例记录最终状态、必要人工决策、可避免的催促或确认、独立盘点或重复工作、中途邀审、提前停止及范围外建议。额外记录可用的耗时、工具调用和 Token。预设的后续输入、状态播报、必要审批和真实阻塞不计入冗余往返。缺少成本数据不估算。
- 先跑匹配样本。对决定是否采纳的差异、偶发失败或前后矛盾，至少再做两次同条件配对，核对原因。普通提示词缩短或单次更快不足以证明收益。只有目标行为改善能重复出现、没有新增必要工作遗漏或权限退化，才保留行为改动。效果在基线波动内则不宣称改善。按案例展示得失，不用总分抵消严重回归。

### 整体完成标准

1. 两个技能各有可追溯的当前版和候选版实测，并有最终组合结果。区分 Codex 原生参照、自然触发、显式遵循、决策模拟和实际执行。
2. 既有约束、明确人工停点、交付和必要验证均保留。对完整目标可以连续实施，对只读请求不越界，对局部异常不放弃其他可执行工作。
3. 每项保留、撤回或未证实的调整都有依据。必需工程检查、最终行为对照和集中审查均有结论。缺少有效的主对照或必需验证时，任务保持进行中或受阻，不能以文档已改计为完成。

## Assumptions

- Codex 是本轮主测宿主。对照在同一宿主内进行，不把 Codex 的默认行为当成 Cursor、Qoder 的保证。后续在已有可用且获授权的其他宿主上，可直接复用 E1 限定修改、E2 连续推进和显式暂停案例，分别记录加载、权限与结果。未实测的宿主标为未验证，不增加本轮安装或跨宿主测试要求。
- 无目标字数、固定删减比例或减少必要验证的指标。
- 执行阶段复用已授权的独立会话能力和现有额度。真实回放会消耗时间及模型额度，先小样本确认隔离有效，复用有效结果。不引入额外付费服务或凭据，不通过修改个人配置构造实验。

## Risks / Recovery

- 若无法隔离本机规则、缺少独立会话权限或模型不可用，先检查受支持的同等隔离入口，核实加载证据。仅缺 Codex 原生参照时，继续主对照并注明原生归因受限。若当前版和候选版无法可靠区分，保留基线，继续可独立完成的条款核对，明确恢复所需条件。条件满足后从缺失配对续跑。
- 已有工作树变化可能污染基线。应用前重查摘要，仅合入本次选定差异，若冲突只暂停相关文件。回退仅撤回自己引入的部分，禁止覆盖用户未提交的修改或删除既有案例。
- 复测暴露缺陷时定位到具体候选。格式约定、数据保护、不可逆操作、真实消费端验收和审批条件不因精简而弱化。涉及新权限或改变成功标准的事项另行决定。

## Handoff Notes

实施时先读本计划进度和当前用户指令，核对两份技能、案例与加载来源，再开始任务 1 固定判据与实测基线。任务之间不设置人工复审点。历史记录只用于追溯，实际评分采用本轮事先冻结的判据。

全库审计的其余事项保留为后续候选。优先关注 session-handoff 的自动写入边界、deep-research 的委派权限和 brainstorming 的逐节确认。只有出现相应的真实触发或明确需求，才另行处理这些技能及知识规则漂移。全局索引、宿主模式和验证成本应分开测量，避免混入本轮。本文不授权实施、改动安装或提交。
