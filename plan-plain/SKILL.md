---
name: plan-plain
description: "Use for development or implementation plans, even brief chat-only plans with acceptance criteria. Create, revise, save or explain plans, including 「简短实施计划」, /plan-plain or 「把计划讲清楚」. Planning alone never permits implementation. Explanation alone never permits rewriting or saving. Skip internal execution lists, execution-only requests and general explanations (eli5)."
---

# plan-plain — Create actionable plans in plain language

## Quick Reference

**Planning alone stops after self-review and delivery in any host mode.** Execute only within explicit instructions and host permissions.

| Stage | Action | Exit |
|------|--------|------|
| 0 Detect | Is this a planning point (creation, revision, saving or explanation)? | Continue if yes, otherwise exit |
| 1 Clarify | P0 scope → P1 method → P2 core design → P3 permission (only as many questions as necessary) | Requirements and boundaries settled |
| 2 Plan | Define tasks, dependencies, autonomous decisions and overall acceptance | Ready for continuous work when authorized |
| 3 Save | Write to plans only when decisions are complete | Tell the user the path |
| 4 Plain language | Require ## 人话版 with five ordered sections | Top of the plan |

**Mandatory order, omit or reorder nothing:** 一句话 (one sentence) → 为什么 (why) → 步骤白话 (plain steps) → 怎样算完成 (completion) → 易踩坑 (pitfalls).

**Audience:** human developers reviewing or implementing the plan. Remove artificial planning jargon without talking down to them.

## When to use

- Include user requests for plans, decomposition, milestones, migration or change proposals, revisions and explanations, even in a short chat reply. Include formal proposals and documents with multiple executable tasks and acceptance criteria, including project plan files.
- The user names `plan-plain` or `/plan-plain`, or asks for a plain explanation (“人话版 / 大白话 / 把计划讲清楚 / 这计划看不懂”).

Exclude internal steps during execution. “Implement the plan” alone never requires drafting or saving another plan. Use eli5 for unrelated explanations.

## Workflow

### Step 0: Determine authority

- Creating, revising, saving or explaining a plan, approving it (“the plan looks good”) or including work in scope grants no implementation authority by itself. Planning permits read-only research, clarification and Step 3 saving only. Explanation alone stays in chat. No changes to business code, tests, configuration or other files. Do not install, migrate, invoke implementation skills or run planned work or acceptance commands.
- “Implement the plan” covers all agreed work by default. “Plan then execute directly” starts after self-review. Respect the latest instruction, host limits, named boundaries and explicit waits. Internal steps, updates, equivalent choices and intermediate acceptance never reset authority or require a new plan. The file grants no commit, push or scope expansion.
- Only during authorized execution, prefer scope-guard for complex work. Without it, implement, verify, repair and advance after acceptance in dependency order. Isolate local blockers and continue independent work. Report outcomes and gaps at the authorized boundary, overall acceptance or exhaustion of authorized actions.

For an overview-only addition, check the existing body and optionally skip ahead to Step 4. Never invent details.

### Step 1: Clarify only where information is missing

Reuse available evidence and decisions. Ask only unresolved questions affecting business meaning, scope, architecture or authority that you cannot verify. Skip settled axes. Choose equivalent implementations, local organization, debugging and verification yourself. Resolve in this order.

| Priority | Axis | Questions |
|--------|----|--------|
| P0 | Scope | Goal, boundaries, success criteria, inclusions and exclusions and modules the user most wants left alone |
| P1 | Method and tools | Architecture, patterns, language, framework and toolchain constraints |
| P2 | Core design | Key abstractions, data flow, division of responsibilities and why |
| P3 | Modification authority | Determine yes or no for each item. Silence is never permission |

**Without explicit P3 permission do not assume changes to shared libraries, public APIs, tooling, engineering infrastructure, project structure or boundaries.** List required changes under Assumptions and flag them as unconfirmed in Risks. Offer a fallback preserving the foundation where possible.

List reasonable assumptions separately under **Assumptions**. Never leave them implicit.

When creating or revising a complex plan, apply scope-guard by name. Reuse it if loaded. For simple plans or if unavailable, check goals, authority, necessity, dependencies, deferrals and stop conditions directly. Preserve confirmed choices without repeated questions. Skip this scope check for explanation or overview-only additions.

### Step 2: Build an executable skeleton

Cover the following. Combine overlapping sections for simple plans. Chat may omit Summary. Step 3 requires it on disk. Fix sequence and implementation choices in advance only where they affect results.

| Content | Required detail |
|---|---|
| Summary | Goal, success criteria and current conclusions |
| Background | Problem, goal and expected benefit |
| Scope | Deliverable, verifiable capabilities and explicit exclusions |
| File Structure | Paths and each file's responsibility |
| Tasks | Number and name, goal, inputs, outputs, affected files and observable acceptance or verification command |

**Task decomposition rules**

1. **MVP first:** identify the earliest usable outcome advancing the milestone. Size tooling to proven reuse and expected lifetime. Keep optional improvements off the critical path until evidence warrants them.
2. **Vertical slices:** make each user outcome independently deliverable and verifiable. Group preflight, batches, tests, repairs and retests under that outcome unless separately requested. Avoid technical layers such as all data before all UI.
3. **Consistent names:** types, methods and paths must match across tasks. Never call the same operation `clearLayers()` in Task 3 and `clearFullLayers()` in Task 7.
4. **No placeholders:** TBD, TODO, “complete implementation”, “add appropriate error handling”, “similar to Task N” and their equivalents fail the plan.

Add Phases and Risks & Open Questions for larger plans as useful.

### Continuous execution and progress

For simple plans include these details in tasks and acceptance. For multiple stages, critical dependencies, long verification or interruption recovery, state them once in execution instructions.

- Separate proposals from authority. Record decisions, autonomous choices, prohibitions, deferrals and human checkpoints.
- Define prerequisites, failure checks or alternatives, independent work, user decisions and deferrable inherited issues. For blockers specify resumption evidence and next action. Include downstream access and location in acceptance when others depend on delivery.
- The agent checks task outcomes and stage readiness by default. Overall acceptance requires final versions, integration checks and deliverables. Separate inherited failures, unrun checks and new regressions.
- Name every numbered task, stage, issue, decision and risk in plans, progress, exceptions, handoffs and summaries. Example: “Task 2, validate imported samples, passed.”

For complex saved plans put one ## 执行进度 section immediately after the complete overview and before the body. Give each task one row, initially 未开始. Preserve verified status when revising. Replace the sample tasks below with real work.

```markdown
## 执行进度

整体未开始，已完成 0/2。下一步执行任务 1 核对导入样本。当前无阻塞或延期。

| 任务 | 状态 | 验证证据及版本 |
|---|---|---|
| 任务 1 核对导入样本 | 未开始 | 尚未验证 |
| 任务 2 验证导入结果 | 未开始 | 尚未验证 |
```

During authorized implementation of a named formal plan update the original progress section at milestones with latest results, current task, next step, blockers and deferrals. Under write limits, read-only instructions or a request to leave the plan unchanged report only in chat. Use only 未开始, 进行中, 已完成, 受阻, 已延期. Planning alone never executes tasks or fabricates results.

### Step 3: Save only when decision-complete

Respect chat-only and write limits. Save only with clear goals and success criteria, explicit boundaries and exclusions, settled high-impact decisions and individually testable tasks. Otherwise refine in chat only.

- Use the project's plans directory, default .agents/plans/ unless project instructions override.
- Name files descriptively and add a date when necessary.
- Supply execution context including Summary, Current State, Relevant Context, Implementation, Test Plan, Risks/Assumptions and Handoff Notes (what to read first, verify first and avoid).
- Return the full path and key scope.
- Closure applies only during implementation. After final acceptance migrate durable conclusions and update the knowledge index per project rules and authorization. Remove a plan only if required by the project, deletion is authorized and the final record has version history. Otherwise preserve the execution record.

### Step 4: Mandatory plain-language section

**Both chat and saved plans require a plain-language overview.** For saved plans use these literal headings in the fixed order. Localize the content for the user.

```markdown
## 人话版

### 一句话
…

### 为什么
…

### 步骤白话
…

### 怎样算完成
…

### 易踩坑
…
```

**Position:** immediately after Summary, or after the title and before details for chat without Summary. Include exactly once.

**Section contracts**

| Section | Requirement |
|----|------|
| 一句话 | What changes, preferably within 40 Chinese characters |
| 为什么 | Consequences of inaction or the actual pain point, at most two sentences |
| 步骤白话 | Translate tasks into concrete sequence and visible results. Never just repeat task titles. For multi-stage plans, briefly state how far work can proceed continuously once authorized, which checks run automatically and when, if ever, the user must step in. |
| 怎样算完成 | Short observable outcomes aligned to acceptance |
| 易踩坑 | One to three easily misunderstood boundaries, assumptions or terms. If none use 暂无 |

**Language rules for developers**

- Short sentences. Conclusion before details. Include any premise, change from a prior plan or acceptance condition that affects what the reader can authorize or expect. Use the existing five sections. For example, if release needs separate approval, say so alongside the verification outcome.
- Never leave internal abbreviations unexplained. Define necessary terms in one parenthetical sentence.
- Analogies require the literal explanation alongside them. Never substitute an analogy for the mechanism.
- Do not exaggerate or hide material restrictions.
- **Match the body:** no additional promises or omitted prohibitions.
- Prefer one screen (about 15–35 lines). For long plans you may group steps by phase, but each step must show a visible completion outcome.

### Step 5: Self-review after drafting

Use the checklist before delivery or saving. Could work continue to final delivery if the user authorizes it and leaves? Resolve foreseeable choices, recovery, independent or parallel work, human steps and final checks. Clarify only genuinely missing key decisions. Decide routine technical details yourself. Preserve required checks and agreed scope. Explain only material deviations. Add no approval gates.

Deliver the reviewed plan or explanation with the path if saved. Stop for planning alone.

## Anti-patterns

- Draft files with open decisions, implicit permissions or vague acceptance.
- Task titles or analogies in place of concrete steps in `## 人话版`.
- Layer-by-layer work or separate approval for each internal check.

## Checklist

- [ ] Confirm the planning point, authority and necessary P0–P3 decisions. Never assume foundational permissions.
- [ ] Cover Background, Scope, File Structure and Tasks. Map every requirement to a necessary outcome or explicit exclusion. Check individual acceptance, stopping conditions and overall verification.
- [ ] Replace every prohibited placeholder. Match names, paths and interfaces across tasks. Check execution boundaries, progress for complex saved plans and descriptive numbered references.
- [ ] Verify the five sections of `## 人话版` in position and order, concise terms and literal explanations. Read it alone for proposed changes, proof and remaining permissions. Restore missing context and match the body.
- [ ] Save only settled, authorized plans. Give the path. Planning alone changes only the agreed plan file and stops after delivery.

## Related skills

- Plain explanations for any topic or audience → eli5.
- Document placement and retirement → project conventions such as project-doc-organization.
- Session transitions → session-handoff. Plan Handoff Notes only support that plan. A cross-session handoff references the plan path without repeating it.
