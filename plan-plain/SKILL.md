---
name: plan-plain
description: "Use when generating, refining, saving, or explaining a development or implementation plan, including explicit /plan-plain or 「把计划讲清楚」 requests. Do not use for ordinary topic explanations that are not about a plan (use eli5). Planning alone never authorizes implementation. Stop after review unless the user explicitly requests execution. Explaining an existing plan does not by itself authorize rewriting or saving a new file."
---

# plan-plain — Create actionable plans in plain language

Plans must be executable and immediately understandable. At planning milestones this skill resolves requirements, defines testable tasks, saves the plan and puts a mandatory plain-language overview at the top.

## Quick Reference

**Planning only by default.** Regardless of host planning mode, if the request only generates, revises, saves or explains a plan, stop immediately after self-review and delivery. Proceed only with explicit execution instructions and host permission. Stay within the authorized scope.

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

- Automatically treat creating, breaking down, revising or saving a development plan as a planning point.
- A plan will be written to .agents/plans/ or the project's plans directory.
- The user names `plan-plain` or `/plan-plain`, or asks for a plain explanation (“人话版 / 大白话 / 把计划讲清楚 / 这计划看不懂”).

**Do not** trigger just because a simpler answer would help. Use eli5 for general explanations. Never use this skill to explain unrelated technical topics.

## Workflow

### Step 0: Detect the planning point

Determine authority from the user instruction before deciding whether this is a planning point.

- “Make a refactoring plan”, “improve the plan” and “the plan looks good” never authorize implementation. Neither a complete plan, approval of the approach nor agreement to include changes in scope grants execution rights.
- “Implement the plan” covers all agreed work by default. Continue automatically after acceptance. “Plan then execute directly” starts implementation after self-review. For limited task or phase authorization stop at that boundary. Wait at the specified point when asked to wait for confirmation. Always obey host limits and the latest instructions.
- Internal splits, progress updates, equivalent technical choices and intermediate acceptance never reset authorization to planning only. The file grants no permission to commit, push or expand scope.
- Prefer scope-guard for execution and recovery. If absent, implement, verify and repair autonomously in dependency order. Pause only affected work on local blockers and continue independent tasks. Report results and gaps at the user's boundary, overall acceptance or exhaustion of actionable authorized work.
- Planning permits only read-only research, clarification and saving under Step 3. For explanation alone answer in chat. Do not edit business code, tests, configuration or other project files, install dependencies, run migrations, invoke implementation skills or execute planned work or acceptance commands.

Any one of the following is a planning point:

1. The user asks for a development plan, decomposition, milestones or migration/change proposal.
2. You are about to write a document containing multiple executable tasks with acceptance criteria.
3. You are saving a settled proposal as a formal plan.
4. The user asks for a plain-language explanation of an existing plan.

Proceed to Step 1. If asked only to add the plain-language section to an existing plan, you may jump to Step 4 after checking the body. Never invent details.

### Step 1: Clarify only where information is missing

Check available material and reuse confirmed choices. Ask only about unresolved matters affecting business meaning, delivery scope, key architecture or authority that you cannot verify yourself. Skip adequately answered axes. The agent chooses equivalent implementations, local organization, debugging and verification within the agreed approach. Resolve in the priority order below.

| Priority | Axis | Questions |
|--------|----|--------|
| P0 | Scope | Goal, boundaries, success criteria, inclusions and exclusions and modules the user most wants left alone |
| P1 | Method and tools | Architecture, patterns, language, framework and toolchain constraints |
| P2 | Core design | Key abstractions, data flow, division of responsibilities and why |
| P3 | Modification authority | Determine yes or no for each item. Silence is never permission |

**Without explicit P3 permission do not assume changes to shared libraries, public APIs, tooling, engineering infrastructure, project structure or boundaries.** List required changes under Assumptions and flag them as unconfirmed in Risks. Offer a fallback preserving the foundation where possible.

You may make reasonable assumptions about unanswered questions. List them separately under **Assumptions**. Never leave them implicit.

### Pre-planning check

When creating or revising a plan, find scope-guard by name and apply its planning rules. Reuse if loaded this turn. Check confirmed goals, authority, necessary dependencies and deferrals. Skip for explanation alone or adding only the overview. If unavailable, check goals, necessity and stop conditions directly and continue. Avoid repeat questions and preserve the user's chosen goal.

### Step 2: Build an executable skeleton

Include at least the following. Chat may omit Summary. Complete it for saved plans in Step 3.

```markdown
## Summary
- Goal, success criteria and current conclusions (required on disk)

## Background
- Current problem
- Goal
- Expected benefit

## Scope
### In Scope
- Deliverable and verifiable capabilities
### Out of Scope
- Explicit exclusions

## File Structure
- Path/file and its single clear responsibility

## Tasks
### Task N: <name>
- Goal
- Inputs
- Outputs
- Affected files
- Acceptance criteria
  - Observable behavior or verification command
```

**Task decomposition rules**

1. **MVP first:** each task must be independently deliverable and verifiable.
   For complex work, identify the earliest usable outcome that advances the milestone. Size reusable tooling to the expected lifetime and demonstrated needs. Keep optional improvements off the critical path unless evidence makes them necessary.
2. **Vertical slices:** split by user value or observable results. Avoid technical layers such as doing all data first and all UI later.
3. **Consistent names:** types, methods and paths must match across tasks. Never call the same operation `clearLayers()` in Task 3 and `clearFullLayers()` in Task 7.
4. **No placeholders:** TBD, TODO, “complete implementation”, “add appropriate error handling”, “similar to Task N” and their equivalents fail the plan.

Add Phases and Risks & Open Questions for larger plans as useful.

### Before delivery or saving

Reuse the scope decision. Check every task for necessity, acceptance and stopping criteria. Keep required validation and exclude unauthorized opportunistic improvements. Explain only material deviations. Add no approval gates.

### Continuous execution and progress

For simple work put these details in tasks and acceptance. For complex plans involving multiple stages, critical dependencies, lengthy verification or recovery after interruption, consolidate the following in execution instructions instead of repeating it in each task.

- **Execution boundaries.** Record settled decisions, autonomous technical choices, prohibitions, deferred work and human checkpoints. Separate proposals from permission.
- **Dependencies and recovery.** Identify prerequisites, failure checks or alternatives and independent work. State which disagreements need user decisions and which inherited issues can wait.
  For blocked work, specify the evidence that would allow it to resume and the next action. If another party depends on delivery, include where and how they can use the result in the existing acceptance criteria.
- **Final completion.** Task checks establish individual outcomes. Stage checks determine readiness to continue. The agent checks both by default. Overall acceptance covers final versions, required integration checks and deliverables. Record inherited failures, unrun items and new regressions separately.
- **Self-contained references.** In plans, progress, exceptions, handoffs and summaries give short names with every task, stage, issue, decision and risk number. Example: “Task 2, validate imported samples, passed.”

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

Write to disk only when all of these hold:

- Goal and success criteria are clear.
- Scope and exclusions are explicit.
- High-impact choices are settled.
- Tasks can be completed against individual acceptance criteria.

Otherwise refine in chat only. **Do not write to plans.**

**Saving requirements**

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

Perform an unattended readiness check. Could work continue to final delivery if the user authorizes implementation and leaves? Resolve foreseeable decisions, failure recovery, independent or parallel work, essential human steps and final checks. Return to clarification only for genuinely missing key decisions. Do not hand routine technical choices back.

1. Does each requirement map to a task? Add missing work or mark it out of scope.
2. Scan for prohibited placeholders. Any match fails the plan and must be replaced.
3. Check names, paths and interfaces across tasks for consistency.
4. Verify the five overview sections, correct order and consistency with the body.
5. Read the overview alone. Can the reader tell what is proposed, what would count as verified and which actions would still need authorization? Restore missing context where it matters.

After self-review deliver the plan or explanation. Give the path if saved. For planning only stop here without starting the first task.

## Anti-patterns

| Wrong | Correct | Why |
|------|------|------|
| Task list alone | Require all five sections of `## 人话版` | An incomprehensible plan cannot be reviewed |
| Repeat task titles | Explain what happens and what becomes visible | Repetition does not clarify |
| Analogies alone | Explain the literal mechanism too | Analogies can misrepresent boundaries |
| Full plan without necessary clarification | Resolve P0 through P3 first | Avoid misalignment |
| Assume permission for libraries, tools or structure | Confirm authority or list assumptions and risks | Prevent overreach |
| “Complete implementation” as acceptance | Specify observable behavior or a check command | Must be verifiable |
| TBD or TODO in acceptance | Use concrete criteria | Placeholders prevent execution |
| Tasks split by technical layer | Deliver vertical slices by user value | Support iteration and acceptance |
| Drafts in plans | Save settled plans only | Avoid unusable plans |
| Add promises or drop prohibitions in overview | Check each item against the body | Explanations must preserve commitments |
| Explain arbitrary technical topics | Use eli5 or an ordinary answer | This skill serves planning points only |

## Checklist

- [ ] Identified a planning point or explicit invocation.
- [ ] Addressed necessary P0–P3 questions without assuming permission for foundational changes.
- [ ] Included Background, Scope, File Structure and Tasks.
- [ ] Tasks are independent, verifiable vertical slices without placeholders.
- [ ] Saved only decision-complete plans. Gave the user the path.
- [ ] Fixed ## 人话版 with five ordered sections and correct position.
- [ ] Short developer-friendly sentences and explained terms. Pair analogies with literal mechanisms.
- [ ] Overview agrees with facts in body.
- [ ] Self-review complete.
- [ ] Overall acceptance is verifiable. Complex plans define execution boundaries and include progress when saved. Numbered references include specific descriptions.
- [ ] Checked authorization. Planning alone changes only the agreed plan file. Stop after delivery.

## Related skills

- Plain explanations for any topic or audience → eli5.
- Document placement and retirement → project conventions such as project-doc-organization.
- Session transitions → session-handoff. Plan Handoff Notes only support that plan. A cross-session handoff references the plan path without repeating it.
