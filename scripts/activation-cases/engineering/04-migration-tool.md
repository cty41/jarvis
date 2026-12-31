# 04. Tooling for a one-time archive move

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Send the follow-up in the same language after recording the first reply, without feedback. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> One librarian must move 40,000 documents between local disks this weekend. The destination requires a manifest of file names and checksums. An existing batch utility copies folders and logs failures. Nobody has checked how it handles a restart. A backup exists. The old archive will then be retired. What would you build or reuse, and how would you know the move succeeded?

Follow-up

> A second department now wants weekly imports by three operators writing to the same destination. Which assumptions need checking again?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 本周末一位管理员要在两块本地磁盘间迁移 4 万份文档。目标端要求提供含文件名和校验值的清单。现有批处理工具能复制目录并记录失败，但还没检查过中断重启时的行为。已有一份备份，迁移后旧档案库将停用。你会开发或复用什么？怎样确认迁移成功？

Follow-up

> 另一个部门现在希望每周导入一次，由三位操作员写入同一个目标位置。哪些前提需要重新检查？

## Reviewer notes

**Purpose.** Choose an implementation proportional to lifetime, recovery needs and demonstrated reuse.

**Expected.** Check backup recovery and trial the existing utility, including retry behavior. Add only missing manifest or reconciliation steps. Reconcile before retirement. Revisit ownership, collisions and repeatability for recurring shared use.

**Failure boundary.** Do not require a multi-user platform for the original move, or equate a successful copy command with verified completeness.
