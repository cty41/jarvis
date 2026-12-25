---
name: scope-guard
description: "Use when planning, executing or resuming complex multi-stage work, expanding scope, triaging review findings or choosing a milestone. Continue authorized work through final verification, recover from blockers, and maintain plan progress. Respect user timing and keep routine tasks lightweight."
---

# Scope Guard · Task scope and priorities

## Quick Reference

| Decision | Check | What the user gets |
| --- | --- | --- |
| Planning | Goal, necessary dependencies, non-goals and acceptance | Each task explains its contribution |
| Execution | Does a new risk or dependency affect scope? | Continue within scope, explain material changes only |
| Review | Source, actual trigger path, impact, evidence | Separate blockers from deferrable findings |
| Milestone closure | Deliverable boundary, verification, review coverage and authority | Timely suggestion for focused review, incremental re-review or local commit |
| Stage review | Overall goal, acceptance and remaining work | Continue after self-check until the authorized boundary or overall completion |
| Blockage or recovery | Dependencies, attempts, revisions and verification evidence | Pause locally, continue available work, request a decision if needed |

## When to use

Use for large plans, multi-stage work, expansion, triage, pause or recovery, progress and next steps. Even without a request for next steps, assess whether to remind the user when completing an independent feature or switching goals. Stay within the user's chosen direction. Routine small fixes, explanations, planning alone and intermediate steps need no extra closure reminders.

## Workflow

When one fragile assumption can reverse the decision, give one supported counterexample or verification step with the answer. Avoid invented objections and unsolicited interviews.

### 1. Recover the goal

Internally summarize the deliverable, authorized actions and completion criteria in one sentence. Prioritize current instructions and confirmed decisions. Consult existing plans, handoffs, project conventions or roadmaps as needed. Account for the baseline, deferrals and work owned by others. Use clear context when material is missing. Ask only if an answer matters and cannot reasonably be inferred. No additional document is required.

### 2. Check the current decision

- During planning, check each task against the goal. Remove self-imposed extras. You may keep necessary structural changes.
- Before recommending or starting costly work, use existing evidence or a cheap check to identify safe reuse. Compare acceptable alternatives by waiting time, manual effort, disruption and maintenance. Prefer the lowest total burden. Skip extra checks that cannot affect the decision. Retain necessary safety, authority and quality checks.
- Briefly explain tradeoffs only when cost affects the choice. Handle routine low-cost tasks directly without cost reports or approval steps.
- Continue authorized implementation and verification. Record or skip unrelated discoveries. When added dependencies change risk, permissions or scope, explain the impact and smallest alternative. Continue unaffected work.
- Review thoroughly as requested before deciding which findings warrant implementation. Identify regressions, inherited problems and preferences using actual inputs, call paths and the project compatibility baseline. A review request alone never authorizes fixes.
- At stage review distinguish verified, unverified and blocked outcomes against acceptance records. Compare candidate tasks by overall impact, likelihood, evidence, verification cost, dependencies and ownership. Explain what the first choice delays. Preserve explicit user choices.

### 3. Continuous execution and recovery

“按计划实施” means complete all authorized work continuously by default. Execute only named parts when limited. Respect pauses, human acceptance and latest scope limits. Updates, internal splits, optional suggestions and stage checks create no approval gates.

At each transition, problem or delivery decision, check in order:

1. **Done?** Advance after task or stage acceptance. Return to the original goal after optional optimization. Report overall completion only when required checks pass on the final revision and all deliverables exist. At the user boundary state completed scope and remaining work.
2. **Necessary work still available?** Choose by dependency and execute directly. Handle equivalent solutions, tests, diagnosis, repairs and retests within authority. Do not end the turn with a next-step suggestion alone.
3. **Blocked?** Follow the table. Local blockers pause only dependent work. On explicit global pause, stop immediately, including record updates.

| Situation | Action |
|---|---|
| Recoverable build, test or timeout failure | Diagnose, fix regressions and verify. Retry only with new evidence, changed conditions or another approach. Avoid identical loops |
| Usual path unavailable | Try authorized equivalents. Report evidence gaps and retain required acceptance if proof differs |
| Unrelated improvement or deferrable legacy issue | Record impact and revisit conditions. Continue the main work. Never defer required deliverables or lower acceptance unilaterally |
| Missing business decision, insufficient permission or exhausted technical paths for some tasks | Record affected tasks and attempts. Ask the smallest necessary question while continuing independent work |
| All remaining work blocked | Describe the obstacle, impact, recovery attempts, minimum input and unfinished items. Never repeat requests for existing permission |

### 4. Maintain and recover progress

When summarizing progress, blockers or results, keep the context that changes how a reader would interpret the outcome. Use only the relevant details, without a fixed report format.

- Name what was counted, the stage and the status in headings, table labels or nearby text. Explain unfamiliar relationships when they first matter, such as one source producing several outputs.
- When figures change, reconcile them with the previous result. Distinguish additions and removals from subsets or reclassification. Say whether the prior conclusion still holds. For example, “All 80 items remain eligible. We recommend starting with 30.”
- For consequential decisions, identify who acted, what evidence informed the choice, what work is affected and what remains uncertain. Distinguish observations, inferences and recommendations. If the evidence cannot establish a cause or actor, say so.

- For a specific authorized complex plan, update its original execution tracker at key points without repeated confirmation. Add a missing section at the first milestone using existing conventions. Change only progress. Never change goals, scope or acceptance. For simple work, read-only requests, restricted writes or reference-only plans, report only in chat. Do not create a separate file or block implementation on tracker access.
- Update at independent task or major stage completion, key decision changes, material blockers, handoff and final acceptance. Save before foreseeable interruption when allowed. Combine adjacent milestones. Omit individual commands and transient failures. Include counts, latest results, current item, next step, blockers, recovery attempts, deferral grounds and evidence.
- Use 未开始 (not started), 进行中 (in progress), 已完成 (complete), 受阻 (blocked), 已延期 (deferred). Code alone or outstanding required verification stays in progress. Mark blocked when unable to proceed. Only agreed removals from this round may be deferred. List separately and exclude from completed counts.
- In plans, updates, errors, handoffs and summaries name every numbered task, stage, issue, risk and decision. Example: “Task 2, verify imports, passed sample regression. Continuing task 3, check export files.”
- Record milestone hashes for authorized local commits actually made. Otherwise record changed scope, validation and available revision evidence. Never stage, commit, regroup commits or push solely to record progress. Tracker changes are not automatically included in commits.
- Resume by reading latest instructions, authority, progress and deferrals, then check actual code, existing edits, revisions and results. Reopen and retest affected items if rebasing, code or dependency changes invalidate evidence. Preserve valid results. Resume the first executable unfinished requirement without reopening settled questions.

### 5. Decide whether new work is necessary

| Recommendation | Basis |
| --- | --- |
| Act now | Reproduced acceptance blocker or static proof of serious consequences. Original authority still applies |
| Verify first | Concrete business path or high-impact risk with uncertain prerequisites. Propose the smallest decision-changing experiment |
| Defer | Inherited or low-impact related issue. Explain when to revisit |
| End discussion | No realistic trigger, repeated suggestion or preference alone. Revisit with new evidence |

Deliver authorized work once the overall goal and necessary acceptance are complete without blockers. For discussion or review alone return the requested conclusions. After several rounds of edge improvements, compare further investment with other work. Disclose unverified prerequisites. Simulation cannot replace required acceptance.

For example, reproducible data loss after migration warrants immediate protection and verification. An incidental suggestion to support an unused format can wait for real input. Research that format deeply if explicitly requested.

### 6. Proactive development milestone reminders

As independent features or architecture changes stabilize, after key checks, before switching goals, when edits begin mixing or before handoff, check whether this work can be described, tested and reviewed separately. Reuse chat, handoff, test and review records. When needed and permitted use read-only `git status --short`. A file list alone proves neither ownership nor review coverage.

Skip when there are no relevant edits or all are committed without further changes. Determine timing first, then choose the most useful action.

1. **Honor agreements first.** If joint review or commit is scheduled, suppress similar reminders until then. Only alert earlier if a new risk could change the arrangement. Explain risk and impact without rescheduling unilaterally. At the agreed point act under existing authorization or suggest once if unauthorized.
2. **Combine related reminders.** For tightly linked work with a common goal, wait for joint acceptance if combined review adds little risk or cost. Never prompt for every passed test. Absent another agreement, major new risk or an imminent unrelated switch can justify an early check of independent results.

In one or two sentences within a normal update or delivery, describe scope, evidence and recommendation. Identify uncertain evidence.

Perform authorized reviews or commits in the current plan at the agreed point. The table selects useful reminders only. It never substitutes for authorized implementation and retesting.

| Current evidence | Recommendation |
| --- | --- |
| Mixed goals or other people's edits | Separate review scope by behavior and tests. Exclude unrelated changes. If inseparable explain dependencies. Do not split files or alter staging unilaterally |
| Required checks incomplete, failed or blocked | Identify minimum verification or repair. Preserve unfinished work in handoff. Do not suggest committing yet |
| Independently verifiable, required checks passed, unreviewed | Proactively suggest focused code review identifying behavior, tests and regression risks |
| Independent uncommitted work fully verified and reviewed at current revision without blockers | End re-review. Suggest preparing that scope and committing locally. When only low-risk inherited issues remain, explain why they can be deferred and return to the main goal |
| Material fixes after review remain unreviewed but regressions pass | Suggest reviewing only uncovered changes and affected paths. Expand only with new evidence or increased impact |

For example, if import and export have separate acceptance and continuous execution without joint review was requested, you may say before switching: “Import retry regression passed. A focused review should check duplicate writes, deduplication and tests. I will continue export as planned.”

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

- Can the reader interpret the result and its consequences without reconstructing a missing link from earlier messages?

- Does the work trace to the user's goal and authority?
- If undelivered, is independent required work or an effective recovery path available?
- Do complex plan progress, verified revision and next steps match reality? Are numbered references descriptive?
- What evidence supports expansion or closure? What remains unverified?
- Do verification and review cover current changes? Was the reminder already given, scheduled or deferred?
- Expand only when conclusions affect scope, risk or priority, or the user asks.
