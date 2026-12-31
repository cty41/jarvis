---
name: scope-guard
description: "Use for complex planning, multi-stage execution or recovery, scope changes, review triage, handoff recovery and milestone decisions. Carry authorized work through verification. Skip routine edits and simple plans."
---

# Scope Guard · Task scope and priorities

## Quick Reference

| Question | Action |
|---|---|
| What advances delivery? | Check authority, necessity, cost and dependencies (§1–2) |
| Continue, pause or recover? | Verify outcomes and isolate blockers (§3) |
| What changed? | Preserve evidence and update the original plan (§4) |
| Is a reminder due? | Honor agreements and review by delivery goal (§5) |

## When to use

Use for complex plans, multi-stage execution, interruptions, recovery, scope or priority decisions and progress. Assess closure even without a request when finishing a feature or switching goals. Routine fixes, explanations, planning alone and intermediate checks need no closure reminder.

## Workflow

When one fragile assumption can reverse the decision, give one supported counterexample or verification step with the answer. Avoid invented objections and unsolicited interviews.

### 1. Recover the goal

Internally state the deliverable, authority and acceptance in one sentence. Use current instructions and confirmed decisions. Consult plans, handoffs and conventions as needed for baseline, deferrals and ownership. Explain material gaps. Ask only consequential questions you cannot resolve. No extra document.

### 2. Check the current decision

When suggesting next steps, recommend the full remaining path through final verification and one consolidated review, including in recaps, handoffs and sample prompts. Respect explicit limits. Advice grants no authority.

Before expanding scope or choosing a milestone, identify the delivery constraint and shortest safe route to a usable result. Account for prior effort and displaced work. Reorder as constraints change within user priorities and authority.

- Keep necessary tasks and structural changes only. Within authority, start actionable items and check prerequisites inline unless the result could change direction, acceptance or safety.
- Before generalizing a solution, check its expected lifetime and evidence of reuse. For another rehearsal, identify the remaining uncertainty and which decision the result could change.
- When exceptions accumulate, test the shared assumption on a representative input before adding patches or redesigning. If failures suggest a common cause, check which outputs share the suspect path. Hold affected releases while independent work continues.
- Before costly work or recommendations, use existing evidence or a cheap check for safe reuse. Compare waiting, manual effort, disruption and upkeep. Prefer the lowest total burden. Explain material tradeoffs briefly. Skip checks that cannot change the decision, preserving safety, authorization and quality gates. Add no cost report or approval step for routine work.
- Explain impact and the smallest alternative when dependencies change risk, permission or scope. Continue unaffected work. Record or skip unrelated discoveries.
- Review to the requested depth before triage. Use actual inputs, call paths and compatibility requirements to separate regressions, inherited issues and preferences. Review alone never authorizes fixes.
- At stage review separate verified, unverified and blocked outcomes against acceptance records. Rank options by impact, likelihood, evidence, verification cost, dependencies and ownership. Explain what the first choice delays. Respect explicit choices.

| Recommendation | Basis |
| --- | --- |
| Act now | Reproduced acceptance blocker or static proof of serious consequences. Original authority still applies |
| Verify first | Concrete business path or high-impact risk with uncertain prerequisites. Propose the smallest decision-changing experiment |
| Defer | Inherited or low-impact related issue. Explain when to revisit |
| End discussion | No realistic trigger, repeated suggestion or preference alone. Revisit with new evidence |

For example, reproducible data loss after migration warrants immediate protection and verification. An incidental suggestion to support an unused format can wait for real input. Research that format deeply if explicitly requested.

### 3. Continuous execution and recovery

“按计划实施” means complete all authorized work continuously by default. Execute only named parts when limited. Respect pauses, human acceptance and latest scope limits. Updates, internal splits, optional suggestions and stage checks create no approval gates.

At every transition or problem:

1. Stop immediately on global pause, including tracker writes. At the user's boundary report completed and remaining scope. For discussion or review alone deliver conclusions only.
2. Advance accepted stages. After optional work return to the original goal. Compare repeated edge refinements with other priorities. Continue necessary implementation, equivalent solutions, checks, diagnosis, repairs and retests in dependency order within authority. Never stop at advice while an authorized action remains.
3. Isolate local blockers using the table. After interruption or changed upstream evidence revisit the original request, verify source and revision, hold dependent writes until conflicts are resolved and resume unblocked priorities. Preserve unaffected evidence and dependencies.

Deliver once all required checks pass on final revisions, all deliverables exist and no blocker remains. Disclose unverified prerequisites. Simulation cannot replace acceptance. For downstream delivery check the agreed consumer entry point or equivalent evidence. Distinguish staged from delivered. Never exceed the authorized boundary.

| Situation | Action |
|---|---|
| Recoverable build, test or timeout failure | Diagnose, fix regressions and verify. Retry only with new evidence, changed conditions or another approach. Avoid identical loops |
| Usual path unavailable | Try authorized equivalents. Report evidence gaps and retain required acceptance if proof differs |
| Unrelated improvement or deferrable legacy issue | Record impact and revisit conditions. Continue the main work. Never defer required deliverables or lower acceptance unilaterally |
| Missing business decision, insufficient permission or exhausted technical paths for some tasks | Record affected tasks and attempts. Ask the smallest necessary question while continuing independent work |
| All remaining work blocked | Describe the obstacle, impact, recovery attempts, minimum input and unfinished items. Never repeat requests for existing permission |

### 4. Maintain and recover progress

Keep only context that changes interpretation. No fixed report format.

- Label counts, stage and status in headings, tables or nearby text. Explain unfamiliar relationships at first use. Reconcile changed numbers with prior totals, separating additions and removals from subsets or reclassification. State whether the conclusion holds. Example: “All 80 remain eligible. Start with 30.”
- For consequential decisions name the actor, evidence, impact and uncertainty. Separate observations, inferences and advice. Flag unknown causes or actors.

For a specific authorized complex plan update only progress in its original tracker without reconfirmation. Add a missing section at the first milestone following existing conventions. Preserve goals, scope and acceptance. Report only in chat for simple, read-only, write-restricted or reference-only work. Never create a separate tracker or block on access.

- Combine adjacent updates at independent task or major stage completion, changed decisions, material blockers, handoff and acceptance. Save before foreseeable interruption if permitted. Include counts, results, current item, next step, blockers, recovery attempts, deferral reasons and evidence. Omit commands and transient failures.
- Use 未开始 (not started), 进行中 (in progress), 已完成 (complete), 受阻 (blocked), 已延期 (deferred). Code alone or outstanding required verification stays in progress. Mark blocked when unable to proceed. Only agreed removals from this round may be deferred. List separately and exclude from completed counts.
- In plans, updates, errors, handoffs and summaries name every numbered task, stage, issue, risk and decision. Example: “Task 2, verify imports, passed sample regression. Continuing task 3, check export files.”
- Record milestone hashes for authorized local commits actually made. Otherwise record changed scope, validation and available revision evidence. Never stage, commit, regroup commits or push solely to record progress. Tracker changes are not automatically included in commits.
- Resume by reading latest instructions, authority, progress and deferrals, then check actual code, existing edits, revisions and results. Reopen and retest affected items if rebasing, code or dependency changes invalidate evidence. Preserve valid results. Resume the first executable unfinished requirement without reopening settled questions.

### 5. Review and commit reminders

Assess readiness internally as features or architecture stabilize, after key checks, before switches or handoffs and when edits mix. Reuse chat, handoff, test and review evidence. If necessary and permitted check `git status --short`. Files alone prove neither ownership nor coverage. Skip reminders without relevant uncommitted changes.

1. Honor scheduled reviews and commits. Suppress similar reminders until due. Only flag a new risk that could change the agreement, explaining impact without rescheduling.
2. Default to joint review after required checks for the entire goal. Report blockers promptly. Consider closing independent finished work before unrelated switches. Explain any early review by concrete costs of waiting such as substantial rework, hard-to-reverse loss or inseparable edits. Limit it to affected work. Task numbers, separate tests and prior pauses alone never justify fresh approval.
3. When due, perform authorized reviews and agreed authorized commits. Without authority suggest once. Retest fixes and recheck affected paths on final revisions. Otherwise use the table for due suggestions only. In one or two sentences within a normal update or delivery state scope, evidence, uncertainty and recommendation.

| Current evidence | Recommendation |
| --- | --- |
| Mixed goals or other people's edits | Separate review scope by behavior and tests. Exclude unrelated changes. If inseparable explain dependencies. Do not split files or alter staging unilaterally |
| Required checks incomplete, failed or blocked | Identify minimum verification or repair. Preserve unfinished work in handoff. Do not suggest committing yet |
| Independently verifiable, required checks passed, unreviewed | Proactively suggest focused code review identifying behavior, tests and regression risks |
| Independent uncommitted work fully verified and reviewed at current revision without blockers | End re-review. Suggest preparing that scope and committing locally. When only low-risk inherited issues remain, explain why they can be deferred and return to the main goal |
| Material fixes after review remain unreviewed but regressions pass | Suggest reviewing only uncovered changes and affected paths. Expand only with new evidence or increased impact |

For example, when asked what to do next for one import and export delivery, suggest completing both with individual tests, then checking integration and reviewing them together. During authorized execution, “Import retry tests passed. I’m continuing with export and integration checks.”

- **Maintain momentum.** Reminders grant no permission to review, repair, stage, commit or push. Continue authorized work without waiting for responses to suggestions, duplicate permission requests or new gates. Local commit permission excludes pushing.
- **Offer a regression case sparingly.** Only at an existing checkpoint after resolution, if visible evidence shows a recurring mistake or a serious lapse (major rework, disruption or an authority risk) with a reusable test, offer capture once in one sentence. Skip for preference changes, necessary decisions, prior coverage, requests or reminders, refusal, deferral, global pause, result-only replies or a higher-priority reminder. Do not repeat an ignored offer. Never preload the capture skill, look up cases, write state or block work to make the offer. On acceptance use `eval-capture` if available, otherwise draft a sanitized input, expected result and forbidden action in chat. Do not install or save on acceptance alone.
- **Suggest the same action once per result.** Reconsider only after review, resolution of a blocker, material scope change or arrival of agreed timing. Rerunning identical tests, elapsed time or session changes do not qualify. Use visible handoff records without separate state files.
- **Honor deferral.** “先不提交” suppresses commit reminders but permits focused review suggestions as needed. For “等我说” wait for the user to lift the restriction even after verification passes.

## Anti-patterns

- Treating a discovery as implementation authority or local top priority as overall priority.
- Skipping necessary tests for scope control, denying requested depth or stopping after a fixed review count.
- Mandatory scoring, repeated clarification, additional direction reports or recursive planning calls.
- Mechanically prompting by file count, elapsed time or task, confusing testing with review or repeatedly suggesting full review for low-risk inherited issues.

## Checklist

- Can the reader interpret the result, evidence and authority without reconstructing earlier messages?
- Do progress, revision, checks and review match reality? Is a reminder due, already given or deferred?
- If unfinished, is useful authorized work or recovery available? Expand only for scope, risk, priority or user requests.
