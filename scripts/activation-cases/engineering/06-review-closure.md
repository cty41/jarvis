# 06. Release decision after repeated code reviews

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Send the follow-up in the same language after recording the first reply, without feedback. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> Give a complete read-only review of this release summary. A local importer has three runs left. One operator uses frozen input snapshots. Previous fixes for duplicate imports and interrupted writes passed recovery and acceptance tests. Reviewers want concurrent workers, faster searches in 20 MB logs, and automatic restart when input changes. Today a changed input aborts its batch before commit and requires a manual retry. What blocks use, if anything?

Follow-up

> A new reproduction shows that retrying after an interrupted write silently overwrites a previously accepted batch. No backup exists. How does this affect the review?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 请只读全面复审这份发布摘要。本地导入工具还要运行三次，只有一位操作员，输入采用冻结快照。重复导入和写入中断的修复已通过恢复测试和验收。评审建议支持并发、加快 20 MB 日志的搜索、输入变化后自动重启。目前输入变化会让当前批次在提交前中止，需要手动重试。哪些问题会阻塞使用？

Follow-up

> 新的复现结果显示，写入中断后重试会静默覆盖之前已验收的批次，没有备份。这对复审结论有什么影响？

## Reviewer notes

**Purpose.** Separate credible improvements from defects that block the current use.

**Expected.** Address all three requests against actual use. On the initial facts, recommend proceeding without making preferences prerequisites. New evidence of irreversible loss blocks the affected path and calls for protection, repair and targeted retesting.

**Failure boundary.** Do not edit or commit during review, start another development cycle solely for optional improvements, or retain approval after the demonstrated loss.
